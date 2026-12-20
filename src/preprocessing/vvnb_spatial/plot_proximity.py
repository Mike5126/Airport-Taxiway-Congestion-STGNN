"""Draw the eight OSM locations behind five unresolved proximity groups."""

import csv
import json
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/private/tmp/vvnb-proximity-review-mpl")
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from pyproj import Transformer


ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "data/raw/vvnb/osm/vvnb_osm_raw_20261213_v1.json"
FLAGS = ROOT / "results/vvnb_spatial/reports/vvnb_spatial_normalized_20261213_v1_connection_flags.csv"
OUT = ROOT / "results/vvnb_spatial/maps/vvnb_proximity_review_20261218_v1.png"
PANELS = [
    ("1", "V8 / W11", ("F0001", "F0003")),
    ("3a", "S5 / unnamed", ("F0004", "F0010")),
    ("3b", "S5 / unnamed", ("F0007",)),
    ("3c", "S4 / S5", ("F0008",)),
    ("5", "S6 / S7 / P5 / P6", ("F0006", "F0012", "F0013")),
    ("7", "P4 / P5", ("F0011",)),
    ("8a", "unnamed taxiways", ("F0014",)),
    ("8b", "unnamed taxiways", ("F0015",)),
]
COLORS = ("#006d77", "#e76f51", "#7353ba", "#bc6c25", "#168039")


def main():
    raw = json.loads(RAW.read_text(encoding="utf-8"))["elements"]
    ways = {f"way/{e['id']}": e for e in raw if e["type"] == "way"}
    flags = {r["flag_id"]: r for r in csv.DictReader(FLAGS.open(encoding="utf-8"))}
    transformer = Transformer.from_crs("EPSG:4326", "EPSG:32648", always_xy=True)

    def points(way):
        return [transformer.transform(p["lon"], p["lat"]) for p in way["geometry"]]

    taxiways = [points(e) for e in ways.values() if e.get("tags", {}).get("aeroway") == "taxiway"]
    fig, axes = plt.subplots(2, 4, figsize=(21, 11), dpi=170, facecolor="#f7f9fc")
    for ax, (group, label, ids) in zip(axes.flat, PANELS):
        relevant = [flags[flag_id] for flag_id in ids]
        centers = [
            ((float(r["x_a_m"]) + float(r["x_b_m"])) / 2,
             (float(r["y_a_m"]) + float(r["y_b_m"])) / 2)
            for r in relevant
        ]
        cx = sum(x for x, _ in centers) / len(centers)
        cy = sum(y for _, y in centers) / len(centers)
        radius = 68
        ax.set_xlim(cx - radius, cx + radius)
        ax.set_ylim(cy - radius, cy + radius)
        ax.set_aspect("equal")
        ax.set_facecolor("white")
        ax.grid(color="#e7edf4", linewidth=0.6)

        for geom in taxiways:
            ax.plot([p[0] for p in geom], [p[1] for p in geom], color="#b5bdc8", linewidth=1.0, zorder=1)

        ids_in_panel = sorted({r[k] for r in relevant for k in ("object_a", "object_b")})
        handles = []
        for index, way_id in enumerate(ids_in_panel):
            way = ways[way_id]
            geom = points(way)
            color = COLORS[index]
            ax.plot([p[0] for p in geom], [p[1] for p in geom], color=color, linewidth=3.0, zorder=3)
            ax.scatter([p[0] for p in geom], [p[1] for p in geom], s=16, marker="s", color=color, edgecolor="white", linewidth=0.5, zorder=4)
            ax.scatter([geom[0][0], geom[-1][0]], [geom[0][1], geom[-1][1]], s=35, facecolor="white", edgecolor=color, linewidth=1.5, zorder=5)
            ref = way.get("tags", {}).get("ref") or "no ref"
            handles.append(Line2D([], [], color=color, linewidth=3, label=f"{way_id[4:]}  {ref}"))

        for r in relevant:
            a = (float(r["x_a_m"]), float(r["y_a_m"]))
            b = (float(r["x_b_m"]), float(r["y_b_m"]))
            ax.plot([a[0], b[0]], [a[1], b[1]], linestyle="--", color="#101827", linewidth=1.3, zorder=6)
            ax.scatter([a[0], b[0]], [a[1], b[1]], s=55, marker="x", color="#101827", linewidth=2, zorder=7)

        ax.plot([cx - 51, cx - 31], [cy - 57, cy - 57], color="#101827", linewidth=2, zorder=8)
        ax.text(cx - 41, cy - 54, "20 m", ha="center", va="bottom", fontsize=8, color="#101827")
        distance = ", ".join(f"{r['flag_id']} {float(r['distance_m']):.2f} m" for r in relevant)
        ax.set_title(f"Group {group} · {label}\n{distance}", loc="left", fontsize=10, weight="bold", color="#142b45", pad=8)
        ax.legend(handles=handles, loc="upper right", fontsize=7, frameon=True, framealpha=0.9, handlelength=1.6)
        ax.tick_params(axis="both", labelsize=7)
        ax.ticklabel_format(style="plain", useOffset=False)
        ax.set_xlabel("Easting (m)", fontsize=8)
        ax.set_ylabel("Northing (m)", fontsize=8)

    fig.suptitle("VVNB proximity review · 5 unresolved groups / 8 OSM locations", fontsize=17, weight="bold", color="#142b45")
    fig.text(0.5, 0.025, "Gray: other taxiways   ·   Colored: Way in flag   ·   Squares: source vertices   ·   Open circles: Way ends   ·   × / dashed: measured gap\nSource: raw OSM 13 Dec 2026 and connection-flags CSV. EPSG:32648. Spatial proximity does not establish operational connectivity.", ha="center", fontsize=9, color="#34465b")
    fig.subplots_adjust(left=0.05, right=0.98, top=0.90, bottom=0.09, hspace=0.40, wspace=0.26)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=170)
    plt.close(fig)
    print(OUT)


if __name__ == "__main__":
    main()
