"""Build a conservative, undirected Physical Graph V1 from normalized VVNB OSM.

Run from project root: .venv-eda/bin/python -m src.graph.vvnb_spatial.build_physical_graph
OSM coordinates and IDs are preserved. Only source-shared OSM node IDs connect ways.
"""

from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from xml.etree import ElementTree as ET
import csv
import hashlib
import io
import json
import os

os.environ.setdefault("MPLCONFIGDIR", "/private/tmp/vvnb-physical-graph-mpl")
os.environ["PROJ_NETWORK"] = "OFF"
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from pyproj import Transformer
from shapely.geometry import LineString

from src.preprocessing.vvnb_spatial.verify import verify as verify_input


ROOT = Path(__file__).resolve().parents[3]
SOURCE_STEM = "vvnb_spatial_normalized_20261213_v1"
STEM = "vvnb_physical_graph_20261213_v1"
DATA_DIR = ROOT / "data/processed/vvnb/physical_graph/v1"
NODES = DATA_DIR / f"{STEM}_nodes.csv"
EDGES = DATA_DIR / f"{STEM}_edges.csv"
GEOJSON = DATA_DIR / f"{STEM}.geojson"
GRAPHML = DATA_DIR / f"{STEM}.graphml"
MANIFEST = DATA_DIR / f"{STEM}.manifest.json"
QC = ROOT / "results/vvnb_spatial/reports" / f"{STEM}_qc.json"
MAP = ROOT / "results/vvnb_spatial/maps" / f"{STEM}.png"
OUTPUTS = (NODES, EDGES, GEOJSON, GRAPHML, QC, MAP, MANIFEST)
SOURCE_GEOJSON = ROOT / "data/processed/vvnb/spatial" / f"{SOURCE_STEM}.geojson"
SOURCE_MANIFEST = ROOT / "data/processed/vvnb/spatial" / f"{SOURCE_STEM}.manifest.json"
SOURCE_FLAGS = ROOT / "results/vvnb_spatial/reports" / f"{SOURCE_STEM}_connection_flags.csv"
PROJECT = Transformer.from_crs(4326, 32648, always_xy=True)

NODE_COLUMNS = ["node_id", "source_osm_node_id", "lon", "lat", "x_m", "y_m",
                "role", "source_way_count", "degree"]
EDGE_COLUMNS = ["edge_id", "source_way_key", "source_way_id", "segment_index",
                "from_node", "to_node", "ref", "length_m", "vertex_count",
                "flag_ids", "review_status", "official_use_approved"]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8")


def csv_payload(rows, columns):
    handle = io.StringIO(newline="")
    writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="raise")
    writer.writeheader()
    for row in rows:
        writer.writerow({column: row.get(column) for column in columns})
    return handle.getvalue().encode("utf-8")


def read_inputs():
    verify_input()
    geo = json.loads(SOURCE_GEOJSON.read_text(encoding="utf-8"))
    with SOURCE_FLAGS.open(newline="", encoding="utf-8") as handle:
        flags = list(csv.DictReader(handle))
    return geo["features"], flags


def build_graph(features, flags):
    taxiways = {f["id"]: f for f in features if f["properties"]["layer"] == "taxiway"}
    excluded = {key: f for key, f in taxiways.items()
                if f["properties"]["source_tags"].get("disused") == "yes"}
    included = {key: f for key, f in taxiways.items() if key not in excluded}
    flag_by_way = defaultdict(list)
    for flag in flags:
        for column in ("object_a", "object_b"):
            flag_by_way[flag[column]].append(flag["flag_id"])

    node_ways = defaultdict(set)
    node_coords = {}
    endpoint_ids = set()
    for key, feature in included.items():
        coords = feature["geometry"]["coordinates"]
        ids = feature["properties"]["source_node_ids"]
        assert feature["geometry"]["type"] == "LineString" and len(coords) == len(ids) >= 2
        endpoint_ids.update((ids[0], ids[-1]))
        for osm_node_id, coord in zip(ids, coords):
            assert osm_node_id is not None
            xy = tuple(coord)
            if osm_node_id in node_coords:
                assert node_coords[osm_node_id] == xy, f"OSM node {osm_node_id} has conflicting coordinates"
            else:
                node_coords[osm_node_id] = xy
            node_ways[osm_node_id].add(key)
    graph_ids = endpoint_ids | {node for node, ways in node_ways.items() if len(ways) > 1}

    nodes = {}
    for osm_node_id in sorted(graph_ids):
        lon, lat = node_coords[osm_node_id]
        x, y = PROJECT.transform(lon, lat)
        node_id = f"osm_node/{osm_node_id}"
        nodes[node_id] = {
            "node_id": node_id, "source_osm_node_id": osm_node_id,
            "lon": lon, "lat": lat, "x_m": x, "y_m": y,
            "role": "shared_way_node" if len(node_ways[osm_node_id]) > 1 else "way_endpoint",
            "source_way_count": len(node_ways[osm_node_id]), "degree": 0,
        }

    edges = []
    for way_key, feature in sorted(included.items()):
        coords = feature["geometry"]["coordinates"]
        ids = feature["properties"]["source_node_ids"]
        split = [i for i, osm_node_id in enumerate(ids) if i in (0, len(ids)-1) or osm_node_id in graph_ids]
        split = sorted(set(split))
        assert split[0] == 0 and split[-1] == len(ids) - 1
        rebuilt = []
        for segment_index, (start, end) in enumerate(zip(split, split[1:]), 1):
            segment = coords[start:end+1]
            rebuilt.extend(segment if not rebuilt else segment[1:])
            line_m = LineString([PROJECT.transform(lon, lat) for lon, lat in segment])
            assert line_m.length > 0, f"Zero-length edge: {way_key}, {segment_index}"
            u, v = f"osm_node/{ids[start]}", f"osm_node/{ids[end]}"
            assert u in nodes and v in nodes
            flag_ids = sorted(set(flag_by_way[way_key]))
            edges.append({
                "edge_id": f"{way_key}/seg/{segment_index:03d}",
                "source_way_key": way_key,
                "source_way_id": feature["properties"]["osm_id"],
                "segment_index": segment_index,
                "from_node": u, "to_node": v,
                "ref": feature["properties"]["ref"],
                "length_m": line_m.length, "vertex_count": len(segment),
                "flag_ids": ";".join(flag_ids),
                "review_status": "review_only" if flag_ids else "provisional",
                "official_use_approved": False,
                "coordinates": segment,
            })
            nodes[u]["degree"] += 1
            nodes[v]["degree"] += 1
        assert rebuilt == coords, f"Way coordinates changed during segmentation: {way_key}"

    assert len({e["edge_id"] for e in edges}) == len(edges)
    assert {e["source_way_key"] for e in edges} == set(included)
    assert len(nodes) == len({n["source_osm_node_id"] for n in nodes.values()})
    overlap = next((f for f in flags if f["kind"] == "LINE_OVERLAP"
                    and set((f["object_a"], f["object_b"])) ==
                    {"way/1312681928", "way/585469903"}), None)
    assert overlap is not None
    for way_key in (overlap["object_a"], overlap["object_b"]):
        assert any(e["source_way_key"] == way_key and overlap["flag_id"] in e["flag_ids"].split(";")
                   for e in edges), f"Overlap source Way missing from graph: {way_key}"
    return nodes, edges, included, excluded


def components(nodes, edges):
    adjacency = {key: set() for key in nodes}
    for edge in edges:
        u, v = edge["from_node"], edge["to_node"]
        adjacency[u].add(v)
        adjacency[v].add(u)
    visited = set()
    sizes = []
    for start in sorted(nodes):
        if start in visited:
            continue
        pending = [start]
        visited.add(start)
        size = 0
        while pending:
            key = pending.pop()
            size += 1
            for other in adjacency[key] - visited:
                visited.add(other)
                pending.append(other)
        sizes.append(size)
    return sorted(sizes, reverse=True)


def geojson_payload(nodes, edges):
    features = []
    for node in nodes.values():
        features.append({"type": "Feature", "id": node["node_id"],
                         "geometry": {"type": "Point", "coordinates": [node["lon"], node["lat"]]},
                         "properties": {"feature_kind": "graph_node", **node}})
    for edge in edges:
        features.append({"type": "Feature", "id": edge["edge_id"],
                         "geometry": {"type": "LineString", "coordinates": edge["coordinates"]},
                         "properties": {"feature_kind": "graph_edge",
                                        **{k: v for k, v in edge.items() if k != "coordinates"}}})
    return encoded({"type": "FeatureCollection", "name": STEM,
                    "coordinate_reference": "EPSG:4326 [longitude, latitude]",
                    "features": features})


def graphml_payload(nodes, edges):
    ns = "http://graphml.graphdrawing.org/xmlns"
    ET.register_namespace("", ns)
    root = ET.Element(f"{{{ns}}}graphml")
    node_keys = {"lon": "double", "lat": "double", "x_m": "double", "y_m": "double",
                 "role": "string", "source_osm_node_id": "long", "source_way_count": "int",
                 "degree": "int"}
    edge_keys = {"source_way_key": "string", "source_way_id": "long",
                 "segment_index": "int", "ref": "string", "length_m": "double",
                 "vertex_count": "int", "flag_ids": "string", "review_status": "string",
                 "official_use_approved": "boolean", "coordinates_json": "string"}
    for target, keys in (("node", node_keys), ("edge", edge_keys)):
        for key, typ in keys.items():
            ET.SubElement(root, f"{{{ns}}}key", id=f"{target}_{key}",
                          **{"for": target, "attr.name": key, "attr.type": typ})
    graph = ET.SubElement(root, f"{{{ns}}}graph", id=STEM, edgedefault="undirected")
    for node in nodes.values():
        element = ET.SubElement(graph, f"{{{ns}}}node", id=node["node_id"])
        for key in node_keys:
            ET.SubElement(element, f"{{{ns}}}data", key=f"node_{key}").text = str(node[key])
    for edge in edges:
        element = ET.SubElement(graph, f"{{{ns}}}edge", id=edge["edge_id"],
                                source=edge["from_node"], target=edge["to_node"])
        for key in edge_keys:
            value = json.dumps(edge["coordinates"], ensure_ascii=False) if key == "coordinates_json" else edge[key]
            if value is None:
                value = ""
            if isinstance(value, bool):
                value = str(value).lower()
            ET.SubElement(element, f"{{{ns}}}data", key=f"edge_{key}").text = str(value)
    ET.indent(root, space="  ")
    return ET.tostring(root, encoding="utf-8", xml_declaration=True) + b"\n"


def qc_payload(features, flags, nodes, edges, included, excluded):
    flag_counts = Counter(f["kind"] for f in flags)
    in_graph = set(included)
    flagged_ways = {e["source_way_key"] for e in edges if e["review_status"] == "review_only"}
    flag_disposition = []
    for flag in flags:
        selected = [key for key in (flag["object_a"], flag["object_b"]) if key in in_graph]
        flag_disposition.append({"flag_id": flag["flag_id"], "kind": flag["kind"],
                                 "in_graph_way_keys": selected,
                                 "other_object_keys": [key for key in (flag["object_a"], flag["object_b"])
                                                       if key not in in_graph]})
    sizes = components(nodes, edges)
    return {
        "graph_id": STEM, "graph_type": "undirected multigraph",
        "source_feature_count": len(features), "source_taxiway_way_count": len(included) + len(excluded),
        "included_taxiway_way_count": len(included),
        "excluded_disused_way_keys": sorted(excluded),
        "node_count": len(nodes), "edge_count": len(edges),
        "nodes_degree_one": sum(n["degree"] == 1 for n in nodes.values()),
        "isolated_nodes": sum(n["degree"] == 0 for n in nodes.values()),
        "connected_component_count": len(sizes), "component_sizes_nodes": sizes,
        "review_only_edge_count": sum(e["review_status"] == "review_only" for e in edges),
        "flagged_included_way_count": len(flagged_ways),
        "provisional_edge_count": sum(e["review_status"] == "provisional" for e in edges),
        "flag_count_by_kind": dict(sorted(flag_counts.items())),
        "flag_disposition": flag_disposition,
        "verified_invariants": [
            "all selected taxiway Ways represented by edges",
            "each edge uses original ordered OSM Way coordinates",
            "source OSM node IDs define graph connections",
            "source overlapping Ways retained separately with review flags",
            "no coordinate snap, intersection insertion, or geometry repair",
        ],
        "interpretation": "Components and degree-one nodes are diagnostics, not confirmed topology defects. All edges await operational approval.",
    }


def map_payload(features, nodes, edges, excluded):
    fig, (overview, detail) = plt.subplots(1, 2, figsize=(15, 6.2),
                                            gridspec_kw={"width_ratios": [1.4, 1]})
    fig.patch.set_facecolor("white")
    for edge in edges:
        xy = [PROJECT.transform(lon, lat) for lon, lat in edge["coordinates"]]
        x, y = zip(*xy)
        color = "#d97706" if edge["review_status"] == "review_only" else "#2473a8"
        overview.plot(x, y, color=color, linewidth=1.6 if color == "#d97706" else .9,
                      alpha=.9, zorder=2 if color == "#d97706" else 1)
    for feature in excluded.values():
        xy = [PROJECT.transform(lon, lat) for lon, lat in feature["geometry"]["coordinates"]]
        x, y = zip(*xy)
        overview.plot(x, y, color="#8b9099", linewidth=1.5, linestyle="--", zorder=3)
    overview.set_title("Physical Graph V1 · mạng taxiway", loc="left", fontsize=12)
    overview.legend(handles=[Line2D([], [], color="#2473a8", label="Chưa có cờ"),
                             Line2D([], [], color="#d97706", label="Cần xem lại"),
                             Line2D([], [], color="#8b9099", linestyle="--", label="disused · ngoài graph")],
                    loc="lower right", fontsize=8)

    focus = {"way/1312681928": ("#c2410c", "Way không có ref"),
             "way/585469903": ("#7c3aed", "Way S3")}
    bounds = []
    by_key = {f["id"]: f for f in features}
    for key, (color, label) in focus.items():
        xy = [PROJECT.transform(lon, lat) for lon, lat in by_key[key]["geometry"]["coordinates"]]
        x, y = zip(*xy)
        detail.plot(x, y, color=color, linewidth=3 if key.endswith("1928") else 1.6,
                    linestyle="-" if key.endswith("1928") else "--", label=label)
        bounds.extend(xy)
    xs, ys = zip(*bounds)
    detail.set_xlim(min(xs)-35, max(xs)+35)
    detail.set_ylim(min(ys)-35, max(ys)+35)
    detail.set_title("F0017 · hai Way chồng hình, giữ riêng", loc="left", fontsize=11)
    detail.legend(loc="lower right", fontsize=8)
    for ax in (overview, detail):
        ax.set_aspect("equal", adjustable="box")
        ax.grid(alpha=.15)
        ax.tick_params(labelsize=8)
        ax.set_xlabel("Easting (m · EPSG:32648)")
        ax.set_ylabel("Northing (m)")
        ax.ticklabel_format(useOffset=False, style="plain")
    fig.suptitle("Nội Bài · đồ thị thử từ OSM, chưa xác nhận kết nối vận hành", fontsize=13)
    fig.tight_layout()
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", dpi=160, facecolor="white")
    plt.close(fig)
    return buffer.getvalue()


def main():
    existing = [str(path) for path in OUTPUTS if path.exists()]
    if existing:
        raise FileExistsError(f"Không ghi đè đầu ra hiện có: {existing}")
    features, flags = read_inputs()
    nodes, edges, included, excluded = build_graph(features, flags)
    qc = qc_payload(features, flags, nodes, edges, included, excluded)
    outputs = [
        (NODES, csv_payload(nodes.values(), NODE_COLUMNS)),
        (EDGES, csv_payload(edges, EDGE_COLUMNS)),
        (GEOJSON, geojson_payload(nodes, edges)),
        (GRAPHML, graphml_payload(nodes, edges)),
        (QC, encoded(qc)),
        (MAP, map_payload(features, nodes, edges, excluded)),
    ]
    manifest = {
        "graph_id": STEM, "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "source": {str(p.relative_to(ROOT)): sha(p.read_bytes()) for p in
                   (SOURCE_GEOJSON, SOURCE_MANIFEST, SOURCE_FLAGS)},
        "source_snapshot_id": "vvnb_osm_raw_20261213_v1",
        "coordinate_reference": {"storage": "EPSG:4326 [lon, lat]", "distance": "EPSG:32648 metres"},
        "rules": {"network_layer": "taxiway", "disused_yes": "exclude from graph, retain as context",
                  "connection": "same source OSM node ID only", "overlap": "retain both Ways, flag review_only",
                  "near_or_crossing_without_shared_id": "flag, do not connect",
                  "official_downstream_use": "all edges unapproved; flagged edges review_only"},
        "files": {str(path.relative_to(ROOT)): {"size_bytes": len(data), "sha256": sha(data)}
                  for path, data in outputs},
        "license": "ODbL 1.0 — © OpenStreetMap contributors",
    }
    outputs.append((MANIFEST, encoded(manifest)))
    for path, data in outputs:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as handle:
            handle.write(data)
    assert all(path.read_bytes() == data for path, data in outputs)
    print(f"Graph V1: {len(nodes)} nodes, {len(edges)} edges, {len(sizes := components(nodes, edges))} components")
    print(f"Way taxiway: {len(included)} trong graph, {len(excluded)} disused ngoài graph")
    print(f"Review only: {qc['review_only_edge_count']} edges từ {qc['flagged_included_way_count']} Way có cờ")
    for path, _ in outputs:
        print(path.relative_to(ROOT))


if __name__ == "__main__":
    main()
