"""Small historical pilot; default prints the plan without connecting to OpenSky."""
import argparse
import hashlib
import importlib.metadata
import importlib.util
import json
import os
import sys
import time
from datetime import datetime, timedelta, timezone
from getpass import getpass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / 'src/collection/vvnb_ground/download_position_full_v2.py'
VN = timezone(timedelta(hours=7))
UTC = timezone.utc
DATES = ('2026-08-05', '2026-08-15', '2026-08-25')
HOURS = (7, 13, 19)


def planned_hours():
    return [datetime.fromisoformat(day).replace(hour=hour, tzinfo=VN)
            for day in DATES for hour in HOURS]


def load_downloader():
    spec = importlib.util.spec_from_file_location('vvnb_downloader', SOURCE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def summarize(df):
    import pandas as pd
    times = pd.to_numeric(df['unix_time'], errors='raise')
    ordered = df.sort_values(['icao24', 'unix_time'], kind='stable')
    gaps = ordered.groupby('icao24')['unix_time'].diff().dropna()
    positive = gaps[gaps > 0]
    nullable = lambda value: None if pd.isna(value) else float(value)
    return {
        'records': len(df),
        'distinct_icao24': int(df['icao24'].nunique()),
        'missing_icao24': int(df['icao24'].isna().sum()),
        'missing_latitude': int(df['latitude'].isna().sum()),
        'missing_longitude': int(df['longitude'].isna().sum()),
        'missing_speed': int(df['speed_knots'].isna().sum()),
        'missing_heading': int(df['heading'].isna().sum()),
        'duplicate_selected_source_fields': int(df.duplicated(subset=[
            'unix_time', 'icao24', 'latitude', 'longitude', 'speed_knots',
            'heading', 'onground', 'gsresolution', 'hcr', 'nic']).sum()),
        'first_unix_time': nullable(times.min()),
        'last_unix_time': nullable(times.max()),
        'positive_gap_median_s': nullable(positive.median()),
        'positive_gap_p95_s': nullable(positive.quantile(.95)),
        'gaps_over_60s': int((gaps > 60).sum()),
        'gaps_over_300s': int((gaps > 300).sum()),
        'dataframe_bytes': int(df.memory_usage(index=True, deep=True).sum()),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument('--auth-only', action='store_true', help='Check connection and schema; no CSV download')
    action.add_argument('--run', action='store_true', help='Download exactly nine one-hour samples')
    args = parser.parse_args()
    slots = planned_hours()
    print('VVNB | August 2026 | 9 hourly samples | Vietnam time UTC+7')
    for dt in slots:
        print(f'{dt.isoformat()} -> {(dt + timedelta(hours=1)).isoformat()} | UTC {dt.astimezone(UTC).isoformat()}')
    if not args.run and not args.auth_only:
        print('Plan only. Use --auth-only first, then --run. Full-month download is not triggered here.')
        return

    # Credentials stay in this process, never in output files or shell arguments.
    username = os.environ.get('OPENSKY_USERNAME') or input('OpenSky username: ')
    os.environ['OPENSKY_USERNAME'] = username.strip().lower()
    if not os.environ.get('OPENSKY_PASSWORD'):
        os.environ['OPENSKY_PASSWORD'] = getpass('OpenSky password (not saved): ')
    if not os.environ['OPENSKY_USERNAME'] or not os.environ['OPENSKY_PASSWORD']:
        raise ValueError('Username/password required; no query issued.')
    os.environ['OPENSKY_TRINO_USERNAME'] = os.environ['OPENSKY_USERNAME']
    os.environ['OPENSKY_TRINO_PASSWORD'] = os.environ['OPENSKY_PASSWORD']
    # Avoid pyOpenSky import-time expiry removing unrelated cached datasets.
    os.environ['OPENSKY_CACHE_NO_EXPIRE'] = '1'
    downloader = load_downloader()
    from pyopensky.trino import Trino
    query = downloader.make_query(Trino())
    query('SELECT current_user AS username')
    schema = query('DESCRIBE position_data4')
    available = set(schema.iloc[:, 0].astype(str).str.lower())
    required = {'hour', 'mintime', 'icao24', 'lat', 'lon', 'groundspeed',
                'heading', 'surface', 'gsresolution', 'hcr', 'nic'}
    if required - available:
        raise RuntimeError(f'Missing schema columns: {sorted(required - available)}')
    print('Connection and required schema: PASS. Data coverage not yet verified.')
    if args.auth_only:
        return

    session = datetime.now(UTC).strftime('%Y%m%dT%H%M%S_%fZ')
    out = ROOT / 'data/raw/vvnb/ground/pilot_aug2026' / session
    out.mkdir(parents=True, exist_ok=False)
    rows = [{'hour_vn': dt.isoformat(), 'status': 'NOT_ATTEMPTED'} for dt in slots]
    manifest = {
        'airport': 'VVNB', 'dataset': 'OpenSky position_data4 selected fields',
        'started_at_utc': datetime.now(UTC).isoformat(),
        'bounds': {'lat': [21.19, 21.25], 'lon': [105.76, 105.85]},
        'surface_filter': True, 'expected_samples': 9,
        'source_script': SOURCE.name,
        'source_script_sha256': hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        'pilot_script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'python': sys.version.split()[0],
        'packages': {name: importlib.metadata.version(name)
                     for name in ('pyopensky', 'pandas', 'SQLAlchemy', 'trino')},
        'queries': [downloader.sql_for(dt) for dt in slots],
        'processing_change_utc': ['2026-08-13T12:10:00+00:00', '2026-08-14T08:10:00+00:00'],
        'limitations': [
            'CSV is a selected-field query export with derived columns, not original radio messages.',
            'SQL bounds exclude NULL coordinates; zero missing coordinates does not prove complete reception.',
            'Bounds are a technical query box, not an airport polygon or verified target classification.',
            'Gaps use earliest reception mintime, within each sampled hour and ICAO24 only; not full trajectories.',
            'Nine sampled hours do not establish coverage or resource needs for the whole month.',
            'A successful empty query is NO_OBSERVATIONS, never an authentication/query error.',
        ],
        'samples': rows,
    }

    def save_manifest():
        downloader.atomic_write(out / 'pilot_manifest.json', lambda p: p.write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8'))

    save_manifest()
    try:
        for dt, row in zip(slots, rows):
            print('Query:', dt.isoformat(), flush=True)
            started = time.monotonic()
            try:
                df = downloader.prepare(query(downloader.sql_for(dt), cached=False), dt)
                elapsed = time.monotonic() - started
                path = out / f'VVNB_{dt:%Y-%m-%d_%H%M}.csv'
                downloader.save_csv(df, path)
                row.update(summarize(df))
                row.update(status='OK' if len(df) else 'NO_OBSERVATIONS',
                           elapsed_seconds=elapsed, csv_file=path.name,
                           csv_bytes=path.stat().st_size,
                           sha256=hashlib.sha256(path.read_bytes()).hexdigest())
                print(row['status'], 'records:', len(df), 'distinct IDs:', row['distinct_icao24'], flush=True)
            except Exception as exc:
                row.update(status='ERROR', error_type=type(exc).__name__)
                print('Pilot stopped:', type(exc).__name__, 'Remaining samples not attempted.', flush=True)
                raise
            finally:
                save_manifest()
    finally:
        done = [r for r in rows if r['status'] in ('OK', 'NO_OBSERVATIONS')]
        manifest['finished_at_utc'] = datetime.now(UTC).isoformat()
        manifest['successful_samples'] = len(done)
        manifest['nonempty_samples'] = sum(r['status'] == 'OK' for r in rows)
        if done:
            mean_bytes = sum(r['csv_bytes'] for r in done) / len(done)
            manifest['rough_projection'] = {
                'month_hours': 744,
                'csv_bytes_from_sample_mean': round(mean_bytes * 744),
                'hourly_plus_merged_csv_bytes': round(mean_bytes * 744 * 2),
                'sequential_query_seconds_from_sample_mean': sum(r['elapsed_seconds'] for r in done) / len(done) * 744,
                'largest_sample_dataframe_bytes': max(r['dataframe_bytes'] for r in done),
                'note': 'Pilot extrapolation only; RAM excludes driver buffers and intermediate copies. Reassess before full month.',
            }
        save_manifest()
        print('Pilot results:', out)


if __name__ == '__main__':
    main()
