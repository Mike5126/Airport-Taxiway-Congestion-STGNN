"""Independently check Physical Graph V1 against normalized OSM and its manifest."""

from collections import Counter, defaultdict
from pathlib import Path
from xml.etree import ElementTree as ET
import csv
import hashlib
import json


ROOT = Path(__file__).resolve().parents[3]
STEM = "vvnb_physical_graph_20261213_v1"
SOURCE_STEM = "vvnb_spatial_normalized_20261213_v1"
DATA = ROOT / "data/processed/vvnb/physical_graph/v1"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def verify():
    manifest = json.loads((DATA / f"{STEM}.manifest.json").read_text(encoding="utf-8"))
    for relative, expected in manifest["source"].items():
        assert sha(ROOT / relative) == expected, f"Source changed: {relative}"
    for relative, expected in manifest["files"].items():
        path = ROOT / relative
        assert path.stat().st_size == expected["size_bytes"], relative
        assert sha(path) == expected["sha256"], relative

    source = json.loads((ROOT / "data/processed/vvnb/spatial" / f"{SOURCE_STEM}.geojson").read_text())
    source_ways = {f["id"]: f for f in source["features"]
                   if f["properties"]["layer"] == "taxiway"}
    excluded = {key for key, f in source_ways.items()
                if f["properties"]["source_tags"].get("disused") == "yes"}
    included = set(source_ways) - excluded
    source_flags = read_csv(ROOT / "results/vvnb_spatial/reports" / f"{SOURCE_STEM}_connection_flags.csv")
    flags_by_way = defaultdict(set)
    for flag in source_flags:
        flags_by_way[flag["object_a"]].add(flag["flag_id"])
        flags_by_way[flag["object_b"]].add(flag["flag_id"])

    nodes = read_csv(DATA / f"{STEM}_nodes.csv")
    edges = read_csv(DATA / f"{STEM}_edges.csv")
    qc = json.loads((ROOT / "results/vvnb_spatial/reports" / f"{STEM}_qc.json").read_text())
    geo = json.loads((DATA / f"{STEM}.geojson").read_text())
    assert len({n["node_id"] for n in nodes}) == len(nodes) == qc["node_count"]
    assert len({e["edge_id"] for e in edges}) == len(edges) == qc["edge_count"]
    assert set(qc["excluded_disused_way_keys"]) == excluded
    assert len(included) == qc["included_taxiway_way_count"]
    node_by_id = {n["node_id"]: n for n in nodes}
    for node in nodes:
        assert node["node_id"] == f"osm_node/{node['source_osm_node_id']}"
    edge_by_id = {e["edge_id"]: e for e in edges}
    assert {e["source_way_key"] for e in edges} == included
    assert not any(e["source_way_key"] in excluded for e in edges)
    by_way = defaultdict(list)
    degree = Counter()
    for edge in edges:
        way = edge["source_way_key"]
        assert edge["edge_id"] == f"{way}/seg/{int(edge['segment_index']):03d}"
        assert edge["from_node"] in node_by_id and edge["to_node"] in node_by_id
        assert float(edge["length_m"]) > 0 and int(edge["vertex_count"]) >= 2
        assert edge["official_use_approved"] == "False"
        expected_flags = flags_by_way[way]
        assert set(filter(None, edge["flag_ids"].split(";"))) == expected_flags
        assert edge["review_status"] == ("review_only" if expected_flags else "provisional")
        by_way[way].append(edge)
        degree[edge["from_node"]] += 1
        degree[edge["to_node"]] += 1
    assert all(int(n["degree"]) == degree[n["node_id"]] for n in nodes)
    assert sum(degree[n["node_id"]] == 1 for n in nodes) == qc["nodes_degree_one"]
    assert sum(e["review_status"] == "review_only" for e in edges) == qc["review_only_edge_count"]

    feature_by_id = {f["id"]: f for f in geo["features"]}
    assert len(feature_by_id) == len(nodes) + len(edges)
    for node in nodes:
        feature = feature_by_id[node["node_id"]]
        assert feature["properties"]["feature_kind"] == "graph_node"
        assert feature["geometry"]["coordinates"] == [float(node["lon"]), float(node["lat"])]
    for way, pieces in by_way.items():
        pieces.sort(key=lambda e: int(e["segment_index"]))
        assert [int(e["segment_index"]) for e in pieces] == list(range(1, len(pieces) + 1))
        original = source_ways[way]
        original_coords = original["geometry"]["coordinates"]
        original_node_ids = original["properties"]["source_node_ids"]
        reconstructed = []
        for edge in pieces:
            feature = feature_by_id[edge["edge_id"]]
            assert feature["properties"]["feature_kind"] == "graph_edge"
            coords = feature["geometry"]["coordinates"]
            assert feature["geometry"]["type"] == "LineString"
            assert len(coords) == int(edge["vertex_count"])
            start = len(reconstructed) - 1 if reconstructed else 0
            end = start + len(coords) - 1
            assert edge["from_node"] == f"osm_node/{original_node_ids[start]}"
            assert edge["to_node"] == f"osm_node/{original_node_ids[end]}"
            assert coords[0] == [float(node_by_id[edge["from_node"]]["lon"]),
                                 float(node_by_id[edge["from_node"]]["lat"])]
            assert coords[-1] == [float(node_by_id[edge["to_node"]]["lon"]),
                                  float(node_by_id[edge["to_node"]]["lat"])]
            reconstructed.extend(coords if not reconstructed else coords[1:])
        assert reconstructed == original_coords, f"Coordinates changed: {way}"

    overlap = next(f for f in source_flags if f["kind"] == "LINE_OVERLAP")
    assert overlap["object_a"] in included and overlap["object_b"] in included
    assert all(all(e["review_status"] == "review_only" for e in by_way[key])
               for key in (overlap["object_a"], overlap["object_b"]))

    ns = {"g": "http://graphml.graphdrawing.org/xmlns"}
    xml = ET.parse(DATA / f"{STEM}.graphml").getroot()
    graph = xml.find("g:graph", ns)
    assert graph is not None and graph.get("edgedefault") == "undirected"
    assert {n.get("id") for n in graph.findall("g:node", ns)} == set(node_by_id)
    xml_edges = graph.findall("g:edge", ns)
    assert {e.get("id") for e in xml_edges} == set(edge_by_id)
    for element in xml_edges:
        edge = edge_by_id[element.get("id")]
        assert {element.get("source"), element.get("target")} == {
            edge["from_node"], edge["to_node"]}
        values = {d.get("key"): d.text for d in element.findall("g:data", ns)}
        assert values["edge_review_status"] == edge["review_status"]
        assert values["edge_official_use_approved"] == "false"
        assert json.loads(values["edge_coordinates_json"]) == feature_by_id[edge["edge_id"]]["geometry"]["coordinates"]
    print(f"PASS: {len(nodes)} nodes, {len(edges)} edges; 131 Way giữ tọa độ; "
          f"3 Way disused ngoài graph; cờ, GeoJSON, GraphML và checksum khớp.")


if __name__ == "__main__":
    verify()
