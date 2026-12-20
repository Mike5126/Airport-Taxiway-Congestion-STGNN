"""VVNB historical ADS-B surface position messages, hourly resumable CSV download.

Version 2: direct SQLAlchemy fetch, without pyopensky progress reporting.
Run one process at a time. Raw messages are retained, including duplicates,
missing quality values and high speeds; cleaning/map matching is a separate step.
"""
import argparse
import os
import shutil
import time
import traceback
from datetime import date, datetime, timedelta, timezone
from getpass import getpass
from pathlib import Path
from uuid import uuid4

import pandas as pd

VN = timezone(timedelta(hours=7))
BASE = ['unix_time', 'icao24', 'latitude', 'longitude', 'speed_knots',
        'heading', 'onground', 'gsresolution', 'hcr', 'nic']
COLUMNS = BASE + ['timestamp_utc', 'timestamp_vn', 'speed_mps', 'airport', 'speed_source']


def sql_for(dt):
    t = int(dt.timestamp())
    return f'''SELECT mintime AS unix_time, icao24, lat AS latitude,
        lon AS longitude, groundspeed AS speed_knots, heading,
        surface AS onground, gsresolution, hcr, nic
    FROM position_data4
    WHERE hour = {t} AND mintime >= {t} AND mintime < {t + 3600}
      AND lat BETWEEN 21.19 AND 21.25
      AND lon BETWEEN 105.76 AND 105.85 AND surface = TRUE'''


def prepare(df, dt):
    if not isinstance(df, pd.DataFrame):
        raise RuntimeError('Unexpected query result (not a DataFrame)')
    if not set(BASE).issubset(df.columns):
        raise ValueError(f'Missing query columns: {set(BASE) - set(df.columns)}')
    df = df[BASE].copy()
    # Do not convert mintime to integer seconds.
    df['unix_time'] = pd.to_numeric(df['unix_time'], errors='raise').astype('float64')
    t = dt.timestamp()
    if not df['unix_time'].between(t, t + 3600, inclusive='left').all():
        raise ValueError('Missing or out-of-hour mintime')
    df['icao24'] = df['icao24'].astype('string')
    df['timestamp_utc'] = pd.to_datetime(df['unix_time'], unit='s', utc=True)
    df['timestamp_vn'] = df['timestamp_utc'].dt.tz_convert(VN)
    df['speed_knots'] = pd.to_numeric(df['speed_knots'], errors='raise')
    df['speed_mps'] = df['speed_knots'] * 0.514444
    df['airport'] = 'VVNB'
    df['speed_source'] = 'adsb_surface'
    return df[COLUMNS].sort_values(['icao24', 'unix_time'], kind='stable')


def atomic_write(path, writer):
    tmp = path.with_name(f'.{path.name}.{uuid4().hex}.tmp')
    try:
        writer(tmp)
        for i in range(5):
            try:
                tmp.replace(path)
                break
            except PermissionError:
                if i == 4:
                    raise
                time.sleep(1)
    finally:
        tmp.unlink(missing_ok=True)


def save_csv(df, path):
    atomic_write(path, lambda p: df.to_csv(p, index=False, lineterminator='\n'))


def make_query(trino):
    """Use the authenticated SQLAlchemy engine, not pyopensky's progress reader.

    The engine API can vary with pyopensky versions. Fail explicitly if the
    installed version does not expose a compatible engine.
    """
    from sqlalchemy import text
    engine = getattr(trino, 'engine', None)
    if engine is None:
        engine = getattr(trino, '_engine', None)
    if callable(engine) and not hasattr(engine, 'connect'):
        engine = engine()
    if not callable(getattr(engine, 'connect', None)):
        raise RuntimeError('Cannot access the pyopensky SQLAlchemy engine. '
                           'Run the diagnostic command in the instructions.')

    def query(sql, cached=False):
        # Existing CSV checkpoints remain the cache. No progress/stat access.
        with engine.connect() as conn:
            with conn.execute(text(sql)) as result:
                columns = list(result.keys())
                records = result.fetchall()
        return pd.DataFrame.from_records(records, columns=columns)
    return query


def query_hour(query, dt, retries):
    for attempt in range(retries):
        try:
            # Fresh query: do not silently reuse older empty pyopensky caches.
            return prepare(query(sql_for(dt), cached=False), dt)
        except Exception:
            traceback.print_exc()
            if attempt + 1 == retries:
                raise
            delay = 15 * 2**attempt
            print(f'Retry in {delay}s ({attempt + 2}/{retries})', flush=True)
            time.sleep(delay)


def read_checkpoint(path, dt):
    df = pd.read_csv(path, dtype={'icao24': 'string'}, float_precision='round_trip')
    if list(df.columns) != COLUMNS:
        raise ValueError('Unexpected checkpoint schema')
    t = dt.timestamp()
    if not df['unix_time'].between(t, t + 3600, inclusive='left').all():
        raise ValueError('Invalid checkpoint timestamps')
    return df


def merge_csv(paths, target):
    # Stream files: no need to load an entire month into memory.
    def writer(tmp):
        with tmp.open('wb') as out:
            out.write((','.join(COLUMNS) + '\n').encode('utf-8'))
            for path in paths:
                with path.open('rb') as src:
                    src.readline()  # skip hourly header
                    shutil.copyfileobj(src, out)
    atomic_write(target, writer)


def run(start, days, out, query, retries=3, retry_empty=False, max_errors=3):
    hourly = out / 'hourly_position_ground'
    hourly.mkdir(parents=True, exist_ok=True)
    dates = [start + timedelta(hours=i) for i in range(days * 24)]
    rows = {dt: {'hour_vn': dt.isoformat(), 'status': 'NOT_ATTEMPTED',
                 'records': None, 'aircraft': None, 'with_speed': None,
                 'with_heading': None, 'source': '', 'error': ''} for dt in dates}
    good_paths = {}
    summary = out / 'coverage_summary.csv'
    # Preload valid checkpoints, even if a later run stops early.
    for dt in dates:
        path = hourly / f'VVNB_{dt:%Y-%m-%d_%H%M}.csv'
        if not path.exists():
            continue
        try:
            df = read_checkpoint(path, dt)
            if df.empty and retry_empty:
                continue
            rows[dt].update(status='OK' if len(df) else 'NO_OBSERVATIONS',
                            records=len(df), aircraft=df['icao24'].nunique(),
                            with_speed=int(df['speed_knots'].notna().sum()),
                            with_heading=int(df['heading'].notna().sum()), source='checkpoint')
            good_paths[dt] = path
        except Exception as e:
            print(f'Invalid checkpoint {path.name}: {e}; will download again.', flush=True)
    def save_summary():
        save_csv(pd.DataFrame(list(rows.values())), summary)
    consecutive_errors = 0
    try:
        for i, dt in enumerate(dates, 1):
            print(f'\n[{i}/{len(dates)}] {dt.isoformat()}', flush=True)
            row = rows[dt]
            if dt in good_paths:
                print(f"Reusing checkpoint: {row['records']} records ({row['status']})", flush=True)
                consecutive_errors = 0
            else:
                path = hourly / f'VVNB_{dt:%Y-%m-%d_%H%M}.csv'
                try:
                    df = query_hour(query, dt, retries)
                    save_csv(df, path)
                    row.update(status='OK' if len(df) else 'NO_OBSERVATIONS',
                               records=len(df), aircraft=df['icao24'].nunique(),
                               with_speed=int(df['speed_knots'].notna().sum()),
                               with_heading=int(df['heading'].notna().sum()), source='query')
                    good_paths[dt] = path
                    consecutive_errors = 0
                    print(f"{row['status']} Records: {len(df)} Aircraft: {row['aircraft']} With speed: {row['with_speed']}", flush=True)
                except Exception as e:
                    row.update(status='ERROR', error=repr(e))
                    consecutive_errors += 1
                    print('ERROR:', repr(e), flush=True)
            if i % 24 == 0 or row['status'] == 'ERROR':
                save_summary()
            if consecutive_errors >= max_errors:
                print('Stopping after consecutive errors; resume with the same command.', flush=True)
                break
    except KeyboardInterrupt:
        print('\nInterrupted. Preserving completed hourly checkpoints.', flush=True)
    finally:
        save_summary()
        complete = len(good_paths) == len(dates)
        filename = 'VVNB_position_all.csv' if complete else 'VVNB_position_partial.csv'
        target = out / filename
        merge_csv([good_paths[dt] for dt in dates if dt in good_paths], target)
        # Avoid stale aggregate names giving a false impression of completeness.
        stale = out / ('VVNB_position_partial.csv' if complete else 'VVNB_position_all.csv')
        if stale.exists():
            stale.unlink()
        print('\nExpected hours:', len(dates))
        print('Completed queries/checkpoints:', len(good_paths))
        for status in ['OK', 'NO_OBSERVATIONS', 'ERROR', 'NOT_ATTEMPTED']:
            print(status + ':', sum(r['status'] == status for r in rows.values()))
        print('Total records:', sum(r['records'] or 0 for r in rows.values()))
        print('Summary:', summary)
        print('Merged:', target)
        print('Note: completed does not mean continuous receiver coverage.')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--start', required=True, type=date.fromisoformat)
    p.add_argument('--days', required=True, type=int)
    p.add_argument('--check-only', action='store_true', help='Test 02:00 and 03:00 of start date; no files written')
    p.add_argument('--retry-empty', action='store_true', help='Re-query successful but empty checkpoints')
    p.add_argument('--retries', type=int, default=3, help='Attempts per failed query')
    p.add_argument('--max-errors', type=int, default=3, help='Stop after this many consecutive failed hours')
    p.add_argument('--out-root', type=Path, default=Path(__file__).resolve().parents[3] / 'data/raw/vvnb/ground/position_messages')
    args = p.parse_args()
    if not 1 <= args.days <= 31 or not 1 <= args.retries <= 5 or args.max_errors < 1:
        p.error('days: 1..31; retries: 1..5; max-errors: positive')
    start = datetime.combine(args.start, datetime.min.time(), tzinfo=VN)
    out = args.out_root / f'{args.start.isoformat()}_{args.days}d'
    os.environ['OPENSKY_USERNAME'] = input('OpenSky username: ').strip()
    os.environ['OPENSKY_PASSWORD'] = getpass('Password: ')
    from pyopensky.trino import Trino
    trino = Trino()
    query = make_query(trino)
    print(query('SELECT current_user AS username').to_string(index=False))
    if args.check_only:
        for offset in (2, 3):
            dt = start + timedelta(hours=offset)
            print('Checking:', dt.isoformat(), flush=True)
            df = query_hour(query, dt, args.retries)
            print('OK' if len(df) else 'NO_OBSERVATIONS',
                  'Records:', len(df), 'With speed:', int(df['speed_knots'].notna().sum()), flush=True)
        return
    run(start, args.days, out, query, args.retries, args.retry_empty, args.max_errors)


if __name__ == '__main__':
    main()
