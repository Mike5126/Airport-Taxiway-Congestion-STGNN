"""Plot raw OSM tags for collection QC; never change source tags or geometry."""
import os
os.environ.setdefault('MPLCONFIGDIR', '/private/tmp/vvnb-spatial-mpl-cache')
import json
import hashlib
import math
from pathlib import Path
from collections import Counter, defaultdict
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / 'data/raw/vvnb/osm/vvnb_osm_raw_20261213_v1.json'
OUT = ROOT / 'results/vvnb_spatial/maps/vvnb_raw_ref_qc_20261213_v1.png'
AUDIT = ROOT / 'results/vvnb_spatial/reports/vvnb_raw_ref_qc_20261213_v1.json'

def main():
    before = RAW.read_bytes()
    elements = json.loads(before)['elements']
    ways = [e for e in elements if e['type']=='way' and e.get('tags',{}).get('aeroway')=='taxiway']
    missing = sorted([e for e in ways if not e['tags'].get('ref')], key=lambda e:e['id'])
    marks = {e['id']:f'M{i:02d}' for i,e in enumerate(missing,1)}
    refs = defaultdict(list)
    for e in ways:
        if e['tags'].get('ref'): refs[e['tags']['ref']].append(e)
    def midpoint(e):
        g=e['geometry']; p=g[len(g)//2];return p['lon'],p['lat']
    fig, axes = plt.subplots(2,1,figsize=(16,13),dpi=160)
    panels=[('All raw taxiway ways: tag completeness',None),('Detail: central/eastern apron-side corridor (visual inspection only)',(105.799,105.819,21.2115,21.222))]
    for ax,(title,limits) in zip(axes,panels):
        for e in elements:
            layer=e.get('tags',{}).get('aeroway')
            if e['type']!='way' or layer not in ('taxiway','runway','apron'): continue
            g=e.get('geometry',[])
            if not g:continue
            xs=[p['lon'] for p in g];ys=[p['lat'] for p in g]
            if layer=='runway':color,lw,style,z='#555555',3,'-',1
            elif layer=='apron':color,lw,style,z='#b7b1a6',1,'-',0
            elif e['tags'].get('disused')=='yes':color,lw,style,z='#a53232',2.2,'--',4
            elif not e['tags'].get('ref'):color,lw,style,z='#d08014',1.6,'-',3
            else:color,lw,style,z='#23618a',1.4,'-',2
            ax.plot(xs,ys,color=color,lw=lw,ls=style,zorder=z)
        for ref, items in refs.items():
            e=max(items,key=lambda e:len(e['geometry']));x,y=midpoint(e)
            if limits and not(limits[0]<x<limits[1] and limits[2]<y<limits[3]):continue
            ax.annotate(ref,(x,y),xytext=(2,4),textcoords='offset points',fontsize=8,color='#174366',bbox=dict(fc='white',ec='none',alpha=.75,pad=.5),zorder=8)
        if limits:
            for e in missing:
                x,y=midpoint(e)
                if marks[e['id']] in {'M02','M09','M14','M16','M18','M20','M33','M39','M48','M52'} and limits[0]<x<limits[1] and limits[2]<y<limits[3]:
                    ax.annotate(marks[e['id']],(x,y),xytext=(2,-8),textcoords='offset points',fontsize=7,color='#8a4e08',zorder=7)
            ax.set_xlim(limits[:2]);ax.set_ylim(limits[2:])
        ax.set_title(title,loc='left',fontsize=13)
        ax.set_aspect(1/math.cos(math.radians(21.22)))
        ax.set_xlabel('Longitude (degrees, EPSG:4326)');ax.set_ylabel('Latitude (degrees, EPSG:4326)')
        ax.grid(alpha=.18)
    handles=[Line2D([],[],color='#23618a',label='Ref present (77 ways, including 3 disused)'),Line2D([],[],color='#d08014',label='Ref missing (57 ways)'),Line2D([],[],color='#a53232',ls='--',label='disused=yes (3 ways)'),Line2D([],[],color='#555555',lw=3,label='Runway'),Line2D([],[],color='#b7b1a6',label='Apron outline')]
    axes[0].legend(handles=handles,fontsize=8,loc='upper right')
    fig.suptitle('VVNB raw OSM collection QC | 13 Dec 2026 | 134 taxiway ways',fontsize=17)
    fig.text(.06,.015,'Source: vvnb_osm_raw_20261213_v1.json. Selected Mxx labels shown for readability; all 57 IDs are in QC JSON.\nMxx is an audit marker, not an assigned ref. No source edits. GMC comparison is qualitative, not georeferenced.',fontsize=9)
    fig.tight_layout(rect=(0,.05,1,.96))
    OUT.parent.mkdir(parents=True,exist_ok=True);AUDIT.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(OUT);plt.close(fig)
    audit={'source':str(RAW.relative_to(ROOT)),'source_sha256':hashlib.sha256(before).hexdigest(),'plot':str(OUT.relative_to(ROOT)),'counts':{'taxiway':len(ways),'ref_present':len(ways)-len(missing),'ref_missing':len(missing),'disused_yes':sum(e['tags'].get('disused')=='yes' for e in ways)},'missing_ref_markers':[{'marker':marks[e['id']],'osm_type':e['type'],'osm_id':e['id'],'label_anchor_lon_lat':midpoint(e)} for e in missing],'note':'Label anchors are source vertices for display, not normalized geometry or inferred refs.'}
    AUDIT.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
    assert RAW.read_bytes()==before
    print(json.dumps({'plot':str(OUT),'audit':str(AUDIT),'counts':audit['counts'],'raw_unchanged':True}))

if __name__=='__main__': main()
