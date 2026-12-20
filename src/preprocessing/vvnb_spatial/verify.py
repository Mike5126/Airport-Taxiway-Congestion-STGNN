"""Read-only verification of the normalized VVNB spatial package."""

from collections import Counter
from pathlib import Path
import csv
import hashlib
import json


ROOT = Path(__file__).resolve().parents[3]
STEM = "vvnb_spatial_normalized_20261213_v1"
MANIFEST = ROOT / "data/processed/vvnb/spatial" / f"{STEM}.manifest.json"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    for relative, expected in manifest["files"].items():
        path = ROOT / relative
        assert path.stat().st_size == expected["size_bytes"], relative
        assert sha256(path) == expected["sha256"], relative
    source = manifest["source"]
    assert sha256(ROOT / source["raw_path"]) == source["raw_sha256"]
    assert sha256(ROOT / source["source_manifest_path"]) == source["source_manifest_sha256"]
    raw = json.loads((ROOT / source["raw_path"]).read_text(encoding="utf-8"))
    geo = json.loads((ROOT / "data/processed/vvnb/spatial" / f"{STEM}.geojson").read_text(encoding="utf-8"))
    qc = json.loads((ROOT / "results/vvnb_spatial/reports" / f"{STEM}_qc.json").read_text(encoding="utf-8"))
    with (ROOT / "results/vvnb_spatial/reports" / f"{STEM}_connection_flags.csv").open(newline="", encoding="utf-8") as handle:
        flags = list(csv.DictReader(handle))
    assert geo["type"] == "FeatureCollection"
    assert len(raw["elements"]) == len(geo["features"]) == qc["object_count"]
    keys = set()
    for original, feature in zip(raw["elements"], geo["features"]):
        key = f"{original['type']}/{original['id']}"
        assert feature["type"] == "Feature" and feature["id"] == key
        assert key not in keys
        keys.add(key)
        props = feature["properties"]
        assert props["object_key"] == key and props["source_tags"] == original.get("tags", {})
        assert props["source_node_ids"] == original.get("nodes")
        geometry = feature["geometry"]
        assert geometry is not None and props["geometry_valid"]
        if original["type"] == "node":
            assert geometry["type"] == "Point"
            assert geometry["coordinates"] == [original["lon"], original["lat"]]
        elif original["type"] == "way":
            original_coords = [[p["lon"], p["lat"]] for p in original["geometry"]]
            if geometry["type"] == "LineString":
                assert geometry["coordinates"] == original_coords
            else:
                assert geometry["type"] == "Polygon"
                assert geometry["coordinates"] == [original_coords]
        else:
            assert original["type"] == "relation" and geometry["type"] in ("Polygon", "MultiPolygon")
            assert props["source_relation_members"] == [
                {"type": m.get("type"), "ref": m.get("ref"), "role": m.get("role")}
                for m in original["members"]
            ]
            expected_outer = [[[p["lon"], p["lat"]] for p in m["geometry"]]
                              for m in original["members"] if m["role"] == "outer"]
            actual_outer = ([geometry["coordinates"][0]] if geometry["type"] == "Polygon"
                            else [poly[0] for poly in geometry["coordinates"]])
            assert actual_outer == expected_outer
    ids = [f["flag_id"] for f in flags]
    assert len(ids) == len(set(ids))
    assigned = Counter(flag_id for feature in geo["features"]
                       for flag_id in feature["properties"]["connection_flag_ids"])
    assert set(assigned) == set(ids) and all(count == 2 for count in assigned.values())
    assert all(f["object_a"] in keys and f["object_b"] in keys for f in flags)
    assert dict(Counter(f["kind"] for f in flags)) == qc["connection_flags_by_kind"]
    print(f"PASS: {len(keys)} đối tượng, {len(flags)} cờ; tọa độ và tag nguồn khớp; checksum các file khớp manifest.")


if __name__ == "__main__":
    verify()
