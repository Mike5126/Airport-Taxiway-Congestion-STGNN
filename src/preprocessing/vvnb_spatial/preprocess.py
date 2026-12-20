"""Normalize the approved VVNB OSM snapshot and flag geometry for human review.

Run from the project root: .venv-eda/bin/python -m src.preprocessing.vvnb_spatial.preprocess
No coordinates, tags, OSM IDs, or connections are edited. Outputs are versioned
and existing outputs are never overwritten.
"""

from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
import csv
import hashlib
import json

from shapely.geometry import mapping

from src.preprocessing.vvnb_spatial import eda


SNAPSHOT = "vvnb_osm_raw_20261213_v1"
VERSION = "v1"
ROOT = Path(__file__).resolve().parents[3]
STEM = f"vvnb_spatial_normalized_20261213_{VERSION}"
GEOJSON_PATH = ROOT / "data/processed/vvnb/spatial" / f"{STEM}.geojson"
MANIFEST_PATH = ROOT / "data/processed/vvnb/spatial" / f"{STEM}.manifest.json"
QC_PATH = ROOT / "results/vvnb_spatial/reports" / f"{STEM}_qc.json"
FLAGS_PATH = ROOT / "results/vvnb_spatial/reports" / f"{STEM}_connection_flags.csv"
OUTPUTS = (GEOJSON_PATH, MANIFEST_PATH, QC_PATH, FLAGS_PATH)

FLAG_COLUMNS = ["flag_id", "kind", "object_a", "object_b", "evidence",
                "distance_m", "overlap_length_m", "lon", "lat",
                "x_a_m", "y_a_m", "x_b_m", "y_b_m"]


def encode_json(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def connection_flags(relations, proximity):
    """Record diagnostics, not connectivity decisions. Distances are EPSG:32648."""
    rows = []
    for record in relations["pairs"].itertuples(index=False):
        if record.overlap_length_m <= 0:
            continue
        rows.append({"kind": "LINE_OVERLAP", "object_a": record.object_a,
                     "object_b": record.object_b, "evidence": "overlapping_line_geometry",
                     "overlap_length_m": record.overlap_length_m})
    for record in relations["points"].itertuples(index=False):
        if record.evidence != "NO_SHARED_NODE_AT_POINT":
            continue
        rows.append({"kind": "POINT_WITHOUT_SHARED_NODE", "object_a": record.object_a,
                     "object_b": record.object_b, "evidence": record.evidence,
                     "lon": record.lon, "lat": record.lat})
    for kind, frame in (("EE_CANDIDATE", proximity["endpoint_pairs"]),
                        ("EL_CANDIDATE", proximity["endpoint_line"])):
        for record in frame.itertuples(index=False):
            if record.evidence == "SHARED_NODE":
                continue
            rows.append({"kind": kind, "object_a": record.object_a,
                         "object_b": record.object_b, "evidence": record.evidence,
                         "distance_m": record.distance_m,
                         "x_a_m": record.x_a, "y_a_m": record.y_a,
                         "x_b_m": record.x_b, "y_b_m": record.y_b})
    rows.sort(key=lambda r: (r["kind"], r["object_a"], r["object_b"],
                             r.get("distance_m", -1), r.get("lon", -1)))
    for number, row in enumerate(rows, 1):
        row["flag_id"] = f"F{number:04d}"
    return rows


def build_products(dataset, geometry_report, scope_report, relations, proximity):
    elements = dataset["elements"]
    geometry_rows = geometry_report["geometry_qc"].set_index("object_key")
    scopes = dict(zip(scope_report["scope"].object_key,
                      scope_report["scope"].scope_class))
    flags = connection_flags(relations, proximity)
    by_object = defaultdict(list)
    for flag in flags:
        by_object[flag["object_a"]].append(flag["flag_id"])
        by_object[flag["object_b"]].append(flag["flag_id"])

    features = []
    for element in elements:
        osm_type, osm_id = element["type"], element["id"]
        key = f"{osm_type}/{osm_id}"
        tags = element.get("tags", {})
        qc = geometry_rows.loc[key]
        geometry = geometry_report["geometries"].get(key)
        properties = {
            "object_key": key, "osm_type": osm_type, "osm_id": osm_id,
            "layer": tags.get("aeroway"), "ref": tags.get("ref"),
            "name": tags.get("name"), "ref_missing": eda.attr_state(tags, "ref") != "present",
            "name_missing": eda.attr_state(tags, "name") != "present",
            "source_tags": tags, "source_node_ids": element.get("nodes"),
            "source_relation_members": [
                {"type": m.get("type"), "ref": m.get("ref"), "role": m.get("role")}
                for m in element.get("members", [])
            ] if osm_type == "relation" else None,
            "geometry_status": qc["build_status"],
            "geometry_valid": bool(qc["is_valid"]) if qc["build_status"] == "BUILT" else None,
            "scope_vs_osm_roi": "ROI_SELF" if key == scope_report["roi_key"] else scopes[key],
            "connection_flag_ids": by_object[key],
        }
        features.append({"type": "Feature", "id": key,
                         "geometry": mapping(geometry) if geometry is not None else None,
                         "properties": properties})

    feature_keys = [f["id"] for f in features]
    assert len(feature_keys) == len(set(feature_keys)) == len(elements)
    assert set(feature_keys) == set(dataset["keys"][i][0] + "/" + str(dataset["keys"][i][1])
                                    for i in range(len(elements)))
    assert all(f["properties"]["source_tags"] == e.get("tags", {})
               for f, e in zip(features, elements))
    counts = Counter(f["properties"]["layer"] for f in features)
    assert dict(counts) == dataset["manifest"]["statistics"]["counts_by_layer"]
    assert all(f["geometry"] is not None and f["properties"]["geometry_valid"]
               for f in features), "Unexpected unbuilt/invalid geometry: review before export"

    collection = {"type": "FeatureCollection", "name": STEM,
                  "crs_description": "EPSG:4326; GeoJSON coordinates are [longitude, latitude]",
                  "features": features}
    qc = {
        "dataset_id": STEM, "source_snapshot": SNAPSHOT,
        "source_sha256": digest(dataset["raw_bytes"]),
        "object_count": len(features), "counts_by_layer": dict(sorted(counts.items())),
        "geometry_type_counts": dict(sorted(Counter(f["geometry"]["type"] for f in features).items())),
        "missing_ref_by_layer": dict(sorted(Counter(f["properties"]["layer"] for f in features
                                                  if f["properties"]["ref_missing"]).items())),
        "duplicate_object_keys": len(feature_keys) - len(set(feature_keys)),
        "invalid_or_unbuilt_geometry": sum(f["geometry"] is None or not f["properties"]["geometry_valid"]
                                           for f in features),
        "scope_vs_osm_roi": dict(sorted(Counter(f["properties"]["scope_vs_osm_roi"]
                                               for f in features).items())),
        "connection_flags_by_kind": dict(sorted(Counter(f["kind"] for f in flags).items())),
        "proximity_thresholds_m": list(proximity["thresholds"]),
        "interpretation": "Flags are locations for review; no snap, connection or graph was created.",
    }
    return collection, qc, flags


def csv_bytes(flags):
    import io
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=FLAG_COLUMNS, extrasaction="raise")
    writer.writeheader()
    for flag in flags:
        writer.writerow({k: flag.get(k) for k in FLAG_COLUMNS})
    return buffer.getvalue().encode("utf-8")


def main():
    existing = [str(path) for path in OUTPUTS if path.exists()]
    if existing:
        raise FileExistsError(f"Đầu ra đã tồn tại, không ghi đè: {existing}")
    dataset = eda.load_snapshot(ROOT, SNAPSHOT)
    raw_before = dataset["raw_bytes"]
    manifest_before = dataset["manifest_bytes"]
    geometry_report = eda.inspect_geometry(dataset)
    scope_report = eda.inspect_spatial_scope(dataset, geometry_report)
    relations = eda.inspect_spatial_relations(dataset, geometry_report)
    proximity = eda.inspect_endpoint_proximity(dataset, geometry_report, (1, 3, 5))
    collection, qc, flags = build_products(dataset, geometry_report, scope_report,
                                            relations, proximity)
    geo_bytes = encode_json(collection)
    qc_bytes = encode_json(qc)
    flag_bytes = csv_bytes(flags)
    manifest = {
        "dataset_id": STEM, "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "source": {"raw_path": str(dataset["RAW_PATH"].relative_to(ROOT)),
                   "raw_sha256": digest(raw_before),
                   "source_manifest_path": str(dataset["MANIFEST_PATH"].relative_to(ROOT)),
                   "source_manifest_sha256": digest(manifest_before)},
        "method": "GeoJSON geometry from EDA strict builder; tags and source IDs copied; QC/flags from EDA checks",
        "coordinates": "EPSG:4326 [lon, lat]; proximity distances EPSG:32648 metres",
        "files": {
            str(path.relative_to(ROOT)): {"size_bytes": len(data), "sha256": digest(data)}
            for path, data in ((GEOJSON_PATH, geo_bytes), (QC_PATH, qc_bytes),
                               (FLAGS_PATH, flag_bytes))
        },
        "license": dataset["manifest"]["license"],
        "limitations": ["OSM ROI has not been independently verified against GMC/AIP geometry",
                        "Connection flags are review candidates, not confirmed defects",
                        "No geometry repair, snapping, graph or map matching was performed"],
    }
    payloads = ((GEOJSON_PATH, geo_bytes), (QC_PATH, qc_bytes),
                (FLAGS_PATH, flag_bytes), (MANIFEST_PATH, encode_json(manifest)))
    for path, data in payloads:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as handle:
            handle.write(data)
    assert dataset["RAW_PATH"].read_bytes() == raw_before
    assert dataset["MANIFEST_PATH"].read_bytes() == manifest_before
    for path, expected in payloads:
        assert digest(path.read_bytes()) == digest(expected)
    print(f"Đã lưu {len(collection['features'])} đối tượng và {len(flags)} cờ cần xem lại.")
    for path, _ in payloads:
        print(path.relative_to(ROOT))


if __name__ == "__main__":
    main()
