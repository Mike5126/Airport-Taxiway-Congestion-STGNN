"""Read-only spatial EDA helpers for notebooks/02_vvnb_spatial_eda.ipynb.

Computations, geometry checks and display functions for EDA 1–5.
No API calls or normalized dataset exports are performed by these helpers.
"""

from pathlib import Path
from collections import Counter
from importlib.metadata import version
import hashlib, html, json, math, os
os.environ.setdefault('MPLCONFIGDIR', str(Path('/private/tmp/vvnb-eda-matplotlib')))
os.environ['PROJ_NETWORK'] = 'OFF'
import pandas as pd
import matplotlib.pyplot as plt
from IPython.display import display, HTML
from shapely.geometry import Point, LineString, Polygon, MultiPolygon
from shapely.ops import transform
from shapely.validation import explain_validity
from shapely import transform as transform_geometry
from pyproj import Transformer
from itertools import combinations
from matplotlib.lines import Line2D

CSS = """<style>
.vvnb-eda{--text:#0f172a;--muted:#475569;--bg:#fff;--alt:#f1f5f9;--border:#cbd5e1;font-family:system-ui,sans-serif;color:var(--text)}
@media(prefers-color-scheme:dark){.vvnb-eda{--text:#f1f5f9;--muted:#cbd5e1;--bg:#1e293b;--alt:#273449;--border:#475569}}
.vscode-light .vvnb-eda{--text:#0f172a;--muted:#475569;--bg:#fff;--alt:#f1f5f9;--border:#cbd5e1}
.vscode-dark .vvnb-eda,.vscode-high-contrast .vvnb-eda{--text:#f1f5f9;--muted:#cbd5e1;--bg:#1e293b;--alt:#273449;--border:#475569}
.vvnb-eda .hero{padding:20px;border-radius:14px;background:linear-gradient(120deg,#12345b,#187daf);color:#fff;margin-bottom:14px}.vvnb-eda .hero h2{color:#fff!important;margin:0 0 8px}
.vvnb-eda .cards{display:flex;flex-wrap:wrap;gap:10px;margin:12px 0}.vvnb-eda .card{background:var(--bg);border:1px solid var(--border);border-top:4px solid #2583b9;border-radius:10px;padding:12px 16px;min-width:110px}.vvnb-eda .value{font-size:1.6em;font-weight:800;color:var(--text)}.vvnb-eda .label{color:var(--muted);font-size:.85em}
.vvnb-eda .scroll{overflow-x:auto;max-height:460px;overflow-y:auto}.vvnb-eda table{width:100%;border-collapse:collapse;margin:10px 0;font-size:.9em}.vvnb-eda table th{background:#163f70!important;color:#fff!important;text-align:left!important;padding:9px;position:sticky;top:0}.vvnb-eda table td{background:var(--bg)!important;color:var(--text)!important;padding:8px;text-align:left!important;border-bottom:1px solid var(--border)}.vvnb-eda table tr:nth-child(even) td{background:var(--alt)!important}.vvnb-eda summary{cursor:pointer;color:var(--text);font-weight:600;padding:8px}.vvnb-eda .small{color:var(--muted);font-size:.85em}
</style>"""
def show(content): display(HTML(CSS + '<div class="vvnb-eda">' + content + '</div>'))
def escape(value): return html.escape(str(value))
def cards(items): show('<div class="cards">' + ''.join(f'<div class="card"><div class="value">{escape(value)}</div><div class="label">{escape(label)}</div></div>' for label,value in items) + '</div>')
def table(df, title=None, collapse=False):
    body = '<div class="scroll">' + df.to_html(index=False,escape=True,na_rep='—') + '</div>'
    if collapse: body='<details><summary>'+escape(title or 'Chi tiết')+'</summary>'+body+'</details>'
    elif title: body='<h4>'+escape(title)+'</h4>'+body
    show(body)
def finish_figure(fig):
    fig.tight_layout()
    display(fig)
    plt.close(fig)

def setup_display():
    """Configure the notebook presentation and display its banner."""
    plt.style.use('default')
    plt.rcParams.update({'figure.facecolor':'#ffffff','axes.facecolor':'#ffffff','text.color':'#0f172a','axes.labelcolor':'#0f172a','xtick.color':'#334155','ytick.color':'#334155','axes.titleweight':'bold','font.size':10,'figure.dpi':110})
    show('<div class="hero"><h2>VVNB · EDA 01–05</h2>READ-ONLY · Attributes · Geometry · Scope · Spatial relations</div>')

def load_snapshot(project_root, snapshot='vvnb_osm_raw_20261213_v1'):
    """Load the unchanged snapshot and validate it against its manifest."""
    ROOT = Path(project_root).resolve()
    SNAPSHOT = snapshot
    RAW_PATH = ROOT/'data/raw/vvnb/osm'/f'{SNAPSHOT}.json'
    MANIFEST_PATH = RAW_PATH.with_name(f'{SNAPSHOT}.manifest.json')
    raw_bytes, manifest_bytes = RAW_PATH.read_bytes(), MANIFEST_PATH.read_bytes()
    payload, manifest = json.loads(raw_bytes), json.loads(manifest_bytes)
    elements = payload['elements']
    layers = ['taxiway','runway','apron','holding_position','parking_position','aerodrome']
    keys = [(e['type'],e['id']) for e in elements]
    source_checks = {
        'SHA256': hashlib.sha256(raw_bytes).hexdigest()==manifest['raw_file']['sha256'],
        'Kích thước': len(raw_bytes)==manifest['raw_file']['size_bytes'],
        'Số đối tượng': len(elements)==manifest['statistics']['element_count'],
        'Thống kê lớp': dict(Counter(e.get('tags',{}).get('aeroway') for e in elements))==manifest['statistics']['counts_by_layer'],
        'Thống kê kiểu OSM': dict(Counter(e['type'] for e in elements))==manifest['statistics']['counts_by_type'],
        'Không có lỗi Overpass trong response': not payload.get('remark'),
    }
    if not all(source_checks.values()):
        table(pd.DataFrame([{'Kiểm tra':k,'Kết quả':'PASS' if v else 'FAIL'} for k,v in source_checks.items()]))
        raise AssertionError('Nguồn không khớp manifest; dừng EDA và kiểm tra trước.')
    return {"ROOT": ROOT, "RAW_PATH": RAW_PATH, "MANIFEST_PATH": MANIFEST_PATH, "raw_bytes": raw_bytes, "manifest_bytes": manifest_bytes, "payload": payload, "manifest": manifest, "elements": elements, "layers": layers, "keys": keys, "source_checks": source_checks}

def show_snapshot(dataset):
    """Present source checks, dataset counts, metadata and runtime versions."""
    elements = dataset["elements"]
    manifest = dataset["manifest"]
    payload = dataset["payload"]
    source_checks = dataset["source_checks"]
    table(pd.DataFrame([{'Kiểm tra':k,'Kết quả':'PASS' if v else 'FAIL'} for k,v in source_checks.items()]))
    cards([('Đối tượng OSM',len(elements)),('Lớp',len(set(e.get('tags',{}).get('aeroway') for e in elements))),('Node',sum(e['type']=='node' for e in elements)),('Way',sum(e['type']=='way' for e in elements)),('Relation',sum(e['type']=='relation' for e in elements))])
    table(pd.DataFrame([
        ['Snapshot',manifest['dataset_id']],['Nguồn',manifest['source']],
        ['Nhận phản hồi',manifest['response_received_at']],
        ['OSM base',payload.get('osm3s',{}).get('timestamp_osm_base')],
        ['CRS nguồn','EPSG:4326 — lon/lat'],['CRS đo tạm','EPSG:32648 — mét'],
        ['License',manifest['license']['name']],
    ],columns=['Thông tin','Giá trị']))
    table(pd.DataFrame([{'Thư viện':name,'Phiên bản':version(name)} for name in ['pandas','shapely','pyproj','matplotlib','nbformat','nbclient','ipykernel']]),'Phiên bản chạy',collapse=True)

def attr_state(tags,key):
    if key not in tags: return 'absent'
    if tags[key] is None: return 'null'
    if isinstance(tags[key],str) and not tags[key].strip(): return 'blank'
    return 'present'

def inspect_attributes(dataset):
    """Compute missing attributes and preserve the source lifecycle evidence."""
    elements = dataset["elements"]
    layers = dataset["layers"]
    attribute_rows=[]
    for e in elements:
        tags=e.get('tags',{})
        row={'osm_type':e['type'],'osm_id':e['id'],'object_key':f"{e['type']}/{e['id']}",'layer':tags.get('aeroway'),
             'ref':tags.get('ref'),'name':tags.get('name'),'ref_state':attr_state(tags,'ref'),'name_state':attr_state(tags,'name')}
        evidence={k:v for k,v in tags.items() if k in ('disused','abandoned','construction','proposed') or k.startswith(('disused:','abandoned:','construction:','proposed:'))}
        row['lifecycle_evidence']=json.dumps(evidence,ensure_ascii=False,sort_keys=True) if evidence else 'Không có tag trạng thái trong nhóm khảo sát'
        row['lifecycle_evidence_present']=bool(evidence)
        attribute_rows.append(row)
    attrs=pd.DataFrame(attribute_rows)
    missing_rows=[]
    for layer in layers:
        a=attrs[attrs.layer.eq(layer)]
        missing_rows.append({'layer':layer,'objects':len(a),'missing_ref':int(a.ref_state.ne('present').sum()),
                             'missing_ref_pct':round(a.ref_state.ne('present').mean()*100,1),
                             'missing_name':int(a.name_state.ne('present').sum()),
                             'missing_name_pct':round(a.name_state.ne('present').mean()*100,1)})
    missing=pd.DataFrame(missing_rows)
    return {"attrs": attrs, "missing": missing}

def show_attribute_results(report):
    """Show missing-attribute tables and their single figure."""
    attrs = report["attrs"]
    missing = report["missing"]
    table(missing,'Thiếu ref/name theo đối tượng OSM')
    table(pd.DataFrame([{'field':field,**attrs[f'{field}_state'].value_counts().reindex(['absent','null','blank','present'],fill_value=0).to_dict()} for field in ('ref','name')]),'Phân biệt absent / null / blank',collapse=True)
    fig,ax=plt.subplots(figsize=(10,4.7))
    missing.set_index('layer')[['missing_ref_pct','missing_name_pct']].plot.barh(ax=ax,color=['#e59b24','#397bb5'],width=.75)
    ax.set(xlim=(0,110),xlabel='Tỷ lệ đối tượng thiếu thuộc tính (%)',ylabel='',title='Thiếu ref và name theo lớp')
    ax.legend(['Thiếu ref','Thiếu name'],loc='lower right');ax.grid(axis='x',alpha=.18);ax.set_axisbelow(True)
    finish_figure(fig)
    table(attrs.loc[attrs.ref_state.ne('present')|attrs.name_state.ne('present'),['object_key','layer','ref','name','ref_state','name_state']], 'Tra cứu toàn bộ đối tượng thiếu ref hoặc name',collapse=True)

def inspect_references(dataset, attribute_report):
    """Inspect exact ref groups, lexical variants and duplicate object keys."""
    layers = dataset["layers"]
    attrs = attribute_report["attrs"]
    present=attrs[attrs.ref_state.eq('present')].copy()
    ref_groups=present.groupby(['layer','ref'],dropna=False).agg(objects=('object_key','size'),object_keys=('object_key',lambda s:', '.join(s))).reset_index()
    reused=ref_groups[ref_groups.objects.gt(1)].sort_values(['objects','layer','ref'],ascending=[False,True,True])
    duplicate_keys=attrs[attrs.duplicated(['osm_type','osm_id'],keep=False)]
    present['ref_compare']=present.ref.astype(str).str.strip().str.upper()
    variants=present.groupby(['layer','ref_compare']).agg(raw_variants=('ref',lambda s:sorted(set(s))),object_keys=('object_key',lambda s:', '.join(s))).reset_index()
    variants=variants[variants.raw_variants.map(len).gt(1)]
    format_flags=present[present.ref.astype(str).ne(present.ref_compare)]
    return {"ref_groups": ref_groups, "reused": reused, "duplicate_keys": duplicate_keys, "present": present, "variants": variants, "format_flags": format_flags}

def show_reference_results(dataset, attribute_report, reference_report):
    """Present repeated refs and source lifecycle tags without inferring activity."""
    layers = dataset["layers"]
    attrs = attribute_report["attrs"]
    reused = reference_report["reused"]
    duplicate_keys = reference_report["duplicate_keys"]
    variants = reference_report["variants"]
    format_flags = reference_report["format_flags"]
    cards([('Nhóm layer/ref nhiều đối tượng',len(reused)),('Khóa type/id trùng',len(duplicate_keys)),('Có tag lifecycle khảo sát',int(attrs.lifecycle_evidence_present.sum())),('Chưa có tag lifecycle khảo sát',int((~attrs.lifecycle_evidence_present).sum()))])
    table(reused,'Mã dùng trên nhiều đối tượng — không tự coi là trùng dữ liệu',collapse=True)
    table(variants,'Biến thể cách ghi ref sau khi so sánh strip/upper')
    table(format_flags[['object_key','layer','ref','ref_compare']],'Ref có khác biệt khoảng trắng/chữ hoa khi so sánh',collapse=True)
    table(attrs[attrs.lifecycle_evidence_present][['object_key','layer','ref','lifecycle_evidence']],'Đối tượng có tag trạng thái')
    table(pd.DataFrame([{'layer':layer,'with_lifecycle_tags':int(attrs[attrs.layer.eq(layer)].lifecycle_evidence_present.sum()),'no_lifecycle_tags':int((~attrs[attrs.layer.eq(layer)].lifecycle_evidence_present).sum())} for layer in layers]),'Độ hiện diện tag trạng thái',collapse=True)

def valid_coordinate(p):
    return (isinstance(p,dict) and all(isinstance(p.get(k),(int,float)) and not isinstance(p.get(k),bool) and math.isfinite(p[k]) for k in ('lon','lat'))
            and -180<=p['lon']<=180 and -90<=p['lat']<=90)

def coordinates(points):
    if not points or not all(valid_coordinate(p) for p in points): raise ValueError('Missing or invalid source coordinates')
    return [(p['lon'],p['lat']) for p in points]

def strict_relation(e):
    if e.get('tags',{}).get('type')!='multipolygon': raise ValueError('Unsupported relation type')
    members=e.get('members',[])
    if not members: raise ValueError('No relation members')
    rings={'outer':[],'inner':[]}
    for member in members:
        if member.get('type')!='way' or member.get('role') not in rings:
            raise ValueError('Unsupported member type/role; no inference applied')
        xy=coordinates(member.get('geometry',[]))
        if len(xy)<4 or len(set(xy))<3 or xy[0]!=xy[-1]:
            raise ValueError('Member ring not already closed/nondegenerate; no joining applied')
        rings[member['role']].append(xy)
    if not rings['outer']: raise ValueError('No outer ring')
    outer=[Polygon(xy) for xy in rings['outer']]
    holes=[[] for _ in outer]
    for xy in rings['inner']:
        hole=Polygon(xy)
        if not hole.is_valid or not all(p.is_valid for p in outer):
            raise ValueError('Cannot safely assign inner ring with invalid ring geometry')
        owners=[i for i,p in enumerate(outer) if p.covers(hole)]
        if len(owners)!=1: raise ValueError('Inner ring has zero/multiple outer candidates')
        holes[owners[0]].append(xy)
    polygons=[Polygon(xy,holes[i]) for i,xy in enumerate(rings['outer'])]
    return polygons[0] if len(polygons)==1 else MultiPolygon(polygons)

def inspect_geometry(dataset):
    """Build in-memory geometry candidates and check source structure without repair."""
    elements = dataset["elements"]
    to_metric=Transformer.from_crs('EPSG:4326','EPSG:32648',always_xy=True)
    geom_rows=[]; geometries={}; relation_members=[]
    standalone_nodes={e['id'] for e in elements if e['type']=='node'}
    standalone_ways={e['id'] for e in elements if e['type']=='way'}
    for e in elements:
        key=f"{e['type']}/{e['id']}";tags=e.get('tags',{})
        row={'object_key':key,'layer':tags.get('aeroway'),'osm_type':e['type'],'ref':tags.get('ref'),
             'build_status':'NOT_BUILT','geometry_type':None,'vertex_count':None,'unique_vertices':None,
             'closed_node_refs':None,'closed_coordinates':None,'adjacent_repeat_pairs':0,
             'missing_standalone_node_refs':0,'node_geometry_count_mismatch':False,
             'is_empty':None,'is_valid':None,'is_simple':None,'validity_reason':None,
             'length_m':None,'perimeter_m':None,'area_m2':None,'note':''}
        try:
            if e['type']=='node':
                xy=coordinates([e]);geom=Point(xy[0]);row.update(vertex_count=1,unique_vertices=1)
            elif e['type']=='way':
                xy=coordinates(e.get('geometry',[]));refs=e.get('nodes',[])
                row.update(vertex_count=len(xy),unique_vertices=len(set(xy)),
                           closed_node_refs=bool(refs) and refs[0]==refs[-1],closed_coordinates=xy[0]==xy[-1],
                           adjacent_repeat_pairs=sum(a==b for a,b in zip(xy,xy[1:])),
                           missing_standalone_node_refs=sum(n not in standalone_nodes for n in refs),
                           node_geometry_count_mismatch=len(refs)!=len(xy))
                if len(xy)<2 or len(set(xy))<2: raise ValueError('Line has fewer than two distinct vertices')
                area_candidate=tags.get('area')=='yes' or (tags.get('aeroway') in ('apron','aerodrome') and tags.get('area')!='no')
                if area_candidate:
                    if not row['closed_coordinates'] or not row['closed_node_refs'] or len(set(xy))<3:
                        raise ValueError('Area candidate is not already a closed nondegenerate ring')
                    geom=Polygon(xy)
                else: geom=LineString(xy)
            elif e['type']=='relation':
                for member in e.get('members',[]):
                    pts=member.get('geometry',[])
                    relation_members.append({'relation':key,'member_type':member.get('type'),'member_id':member.get('ref'),'role':member.get('role'),
                        'vertices':len(pts),'geometry_present':bool(pts),
                        'closed_coordinates':bool(pts) and pts[0]==pts[-1],
                        'standalone_way_present':member.get('ref') in standalone_ways if member.get('type')=='way' else None})
                geom=strict_relation(e)
                pts=[p for m in e.get('members',[]) for p in m.get('geometry',[])]
                xy=coordinates(pts);row.update(vertex_count=len(xy),unique_vertices=len(set(xy)))
            else: raise ValueError('Unsupported OSM element type')
            row.update(build_status='BUILT',geometry_type=geom.geom_type,is_empty=bool(geom.is_empty),
                       is_valid=bool(geom.is_valid),is_simple=bool(geom.is_simple),validity_reason=explain_validity(geom))
            geometries[key]=geom
            if geom.is_valid and not geom.is_empty:
                metric=transform(to_metric.transform,geom)
                if geom.geom_type in ('LineString','MultiLineString'): row['length_m']=metric.length
                elif geom.geom_type in ('Polygon','MultiPolygon'):
                    row.update(area_m2=metric.area,perimeter_m=metric.length)
        except (ValueError,TypeError,KeyError) as exc:
            row['note']=str(exc)
        geom_rows.append(row)
    geometry_qc=pd.DataFrame(geom_rows)
    member_qc=pd.DataFrame(relation_members)
    return {"geometry_qc": geometry_qc, "member_qc": member_qc, "geometries": geometries}

def show_geometry_overview(report):
    """Display geometry construction, validity and relation-member evidence."""
    geometry_qc = report["geometry_qc"]
    member_qc = report["member_qc"]
    cards([('Dựng được geometry',int(geometry_qc.build_status.eq('BUILT').sum())),
           ('Chưa dựng được',int(geometry_qc.build_status.ne('BUILT').sum())),
           ('Geometry invalid',int(geometry_qc.is_valid.eq(False).sum())),
           ('Geometry empty',int(geometry_qc.is_empty.eq(True).sum()))])
    table(geometry_qc.groupby(['layer','geometry_type','build_status'],dropna=False).size().rename('objects').reset_index(),'Biểu diễn hình học tạm theo lớp')
    table(member_qc,'Member của relation: geometry và cấu trúc',collapse=True)

def show_geometry_details(dataset, report):
    """Display structure warnings, metric summaries and one geometry figure."""
    layers = dataset["layers"]
    geometry_qc = report["geometry_qc"]
    warning_mask=(geometry_qc.build_status.ne('BUILT')|geometry_qc.is_valid.eq(False)|geometry_qc.is_empty.eq(True)|geometry_qc.is_simple.eq(False)|geometry_qc.adjacent_repeat_pairs.gt(0)|geometry_qc.node_geometry_count_mismatch)
    geometry_warnings=geometry_qc[warning_mask]
    table(geometry_warnings[['object_key','layer','ref','build_status','is_valid','is_simple','adjacent_repeat_pairs','node_geometry_count_mismatch','validity_reason','note']], 'Cảnh báo hình học/cấu trúc; bảng rỗng nghĩa là không có cảnh báo trong các phép kiểm tra này')
    table(geometry_qc[geometry_qc.osm_type.eq('way')][['object_key','layer','ref','vertex_count','unique_vertices','closed_node_refs','closed_coordinates','missing_standalone_node_refs']], 'Toàn bộ Way và node references',collapse=True)
    measurement=geometry_qc.groupby('layer').agg(objects=('object_key','size'),lines_measured=('length_m','count'),
        min_line_m=('length_m','min'),median_line_m=('length_m','median'),max_line_m=('length_m','max'),
        areas_measured=('area_m2','count'),sum_area_m2=('area_m2',lambda s:s.sum(min_count=1))).reindex(layers).reset_index()
    table(measurement.round(2),'Chiều dài đường / diện tích vùng đo tạm bằng EPSG:32648')
    table(geometry_qc[geometry_qc.osm_type.eq('way')].groupby('layer').agg(ways=('object_key','size'),
        closed_coordinates=('closed_coordinates',lambda s:int(s.eq(True).sum())),
        closed_node_refs=('closed_node_refs',lambda s:int(s.eq(True).sum())),
        adjacent_repeat_pairs=('adjacent_repeat_pairs','sum'),
        node_geometry_count_mismatches=('node_geometry_count_mismatch','sum')).reset_index(),'Độ khép kín và số đỉnh',collapse=True)
    fig,axes=plt.subplots(1,2,figsize=(11,4.2))
    geometry_qc.geometry_type.fillna('NOT_BUILT').value_counts().plot.bar(ax=axes[0],color='#397bb5',rot=20)
    axes[0].set(title='Loại geometry tạm trong EDA',ylabel='Đối tượng',xlabel='')
    values=geometry_qc[geometry_qc.osm_type.eq('way')].vertex_count.dropna()
    axes[1].hist(values,bins=min(20,max(1,values.nunique())),color='#d88d28',edgecolor='white')
    axes[1].set(title='Phân phối số đỉnh của Way',xlabel='Số tọa độ (giữ đỉnh đóng vòng)',ylabel='Way')
    finish_figure(fig)
    table(geometry_qc.sort_values(['layer','object_key']), 'Tra cứu đầy đủ geometry QC theo OSM ID',collapse=True)

def summarize_findings(attribute_report, reference_report, geometry_report):
    """Summarize the same findings for subsequent preprocessing discussions."""
    attrs = attribute_report["attrs"]
    reused = reference_report["reused"]
    geometry_qc = geometry_report["geometry_qc"]
    findings=pd.DataFrame([
        {'Chủ đề':'Thiếu ref taxiway','Ghi nhận':str(int(attrs[attrs.layer.eq('taxiway')].ref_state.ne('present').sum()))+' Way',
         'Hướng cần thảo luận':'Giữ null và OSM ID; đối chiếu nguồn trước khi gán tên.'},
        {'Chủ đề':'Thiếu ref holding / parking','Ghi nhận':str(int(attrs[attrs.layer.isin(['holding_position','parking_position'])].ref_state.ne('present').sum()))+' đối tượng',
         'Hướng cần thảo luận':'Xác định nhu cầu định danh; không suy ra số vị trí vật lý riêng biệt.'},
        {'Chủ đề':'Nhiều đối tượng cùng layer/ref','Ghi nhận':str(len(reused))+' nhóm',
         'Hướng cần thảo luận':'Giữ cấu trúc nguồn; cùng mã không đủ căn cứ gộp hoặc loại.'},
        {'Chủ đề':'Tag lifecycle','Ghi nhận':str(int(attrs.lifecycle_evidence_present.sum()))+' có bằng chứng tag',
         'Hướng cần thảo luận':'Giữ tags nguồn; trạng thái vận hành còn lại chưa xác minh.'},
        {'Chủ đề':'Geometry chưa dựng / invalid','Ghi nhận':str(int(geometry_qc.build_status.ne('BUILT').sum()))+' chưa dựng; '+str(int(geometry_qc.is_valid.eq(False).sum()))+' invalid',
         'Hướng cần thảo luận':'Truy nguyên ID/lý do; chỉ đề xuất sửa sau khi có bằng chứng và phê duyệt.'},
        {'Chủ đề':'Tham chiếu phụ thuộc','Ghi nhận':str(int(geometry_qc.missing_standalone_node_refs.sum()))+' node-reference occurrences không có Node độc lập',
         'Hướng cần thảo luận':'Đánh giá yêu cầu đầu ra; không suy ra mất geometry từ out body geom.'},
    ])
    return findings

def show_findings(findings):
    """Present findings without executing any proposed preprocessing."""
    table(findings,'Danh sách phát hiện — chưa phải kế hoạch xử lý đã duyệt')

def verify_source_unchanged(dataset):
    """Verify source bytes at the end of the notebook and display completion."""
    RAW_PATH = dataset["RAW_PATH"]
    MANIFEST_PATH = dataset["MANIFEST_PATH"]
    raw_bytes = dataset["raw_bytes"]
    manifest_bytes = dataset["manifest_bytes"]
    assert RAW_PATH.read_bytes()==raw_bytes, 'Raw đã thay đổi trong phiên EDA.'
    assert MANIFEST_PATH.read_bytes()==manifest_bytes, 'Manifest đã thay đổi trong phiên EDA.'
    print('PASS — Raw và manifest giữ nguyên byte trong phiên EDA.')


# EDA 4–5: diagnostics only. Original coordinates and OSM tags stay unchanged.
LAYER_COLORS = {'taxiway':'#397bb5','runway':'#374151','apron':'#c69c6d',
                'holding_position':'#9c4ab8','parking_position':'#189b83','aerodrome':'#111827'}
SCOPE_COLORS = {'COVERED':'#267a52','BOUNDARY_INTERSECTION':'#d88d28',
                'OUTSIDE':'#cc4242','NOT_EVALUATED':'#9ca3af'}


def _spatial_context(dataset, geometry_report):
    elements = {f"{e['type']}/{e['id']}": e for e in dataset['elements']}
    source = {k:g for k,g in geometry_report['geometries'].items()
              if not g.is_empty and g.is_valid}
    project = Transformer.from_crs('EPSG:4326','EPSG:32648',always_xy=True).transform
    metric = {k:transform_geometry(g,project,interleaved=False) for k,g in source.items()}
    return elements, source, metric


def inspect_spatial_scope(dataset, geometry_report, roi_key='relation/20136775'):
    """Classify whole source geometry against the chosen OSM ROI, including its boundary."""
    elements, source, metric = _spatial_context(dataset, geometry_report)
    if roi_key not in source or source[roi_key].geom_type not in ('Polygon','MultiPolygon'):
        raise ValueError('Selected ROI must be a valid nonempty source Polygon/MultiPolygon.')
    roi = source[roi_key]
    rows = []
    for key,e in elements.items():
        if key == roi_key: continue
        g = source.get(key)
        if g is None: category = 'NOT_EVALUATED'
        elif roi.covers(g): category = 'COVERED'
        elif roi.intersects(g): category = 'BOUNDARY_INTERSECTION'
        else: category = 'OUTSIDE'
        rows.append({'object_key':key,'layer':e.get('tags',{}).get('aeroway'),
                     'ref':e.get('tags',{}).get('ref'),'geometry_type':g.geom_type if g is not None else None,
                     'scope_class':category})
    scope = pd.DataFrame(rows)
    summary = pd.crosstab(scope.layer,scope.scope_class).reindex(
        index=[x for x in dataset['layers'] if x!='aerodrome'],columns=list(SCOPE_COLORS),fill_value=0)
    return {'roi_key':roi_key,'scope':scope,'summary':summary.reset_index(),
            'elements':elements,'source':source,'metric':metric}


def _draw_geometry(ax,g,color,width=1,alpha=1,fill=False):
    if g.geom_type=='Point':
        ax.scatter([g.x],[g.y],s=12,c=color,alpha=alpha,zorder=4)
    elif g.geom_type in ('LineString','LinearRing'):
        ax.plot(*g.xy,color=color,lw=width,alpha=alpha)
    elif g.geom_type=='Polygon':
        ax.plot(*g.exterior.xy,color=color,lw=width,alpha=alpha)
        if fill: ax.fill(*g.exterior.xy,color=color,alpha=.10)
        for ring in g.interiors: ax.plot(*ring.xy,color=color,lw=width,alpha=alpha)
    elif hasattr(g,'geoms'):
        for part in g.geoms: _draw_geometry(ax,part,color,width,alpha,fill)


def _map_axes(ax,title):
    ax.set_title(title,loc='left',fontsize=11)
    ax.set_aspect('equal');ax.grid(alpha=.16)
    ax.ticklabel_format(style='plain',useOffset=False)
    ax.tick_params(labelsize=8)
    ax.set_xlabel('Easting (m · EPSG:32648)');ax.set_ylabel('Northing (m)')


def _save_map(fig,output_dir,name):
    if output_dir is not None:
        output_dir = Path(output_dir);output_dir.mkdir(parents=True,exist_ok=True)
        fig.tight_layout();fig.savefig(output_dir/name,dpi=150,facecolor='white')
    finish_figure(fig)


def show_spatial_scope(report, output_dir=None):
    scope=report['scope'];counts=scope.scope_class.value_counts()
    cards([('Đối tượng khảo sát',len(scope)),('Được ROI bao phủ',int(counts.get('COVERED',0))),
           ('Giao/chạm biên, không phủ hết',int(counts.get('BOUNDARY_INTERSECTION',0))),
           ('Ngoài ROI',int(counts.get('OUTSIDE',0))),('Chưa đánh giá',int(counts.get('NOT_EVALUATED',0)))])
    table(report['summary'],'Phân loại theo lớp — không tính chính relation ranh giới')
    table(scope[scope.scope_class.ne('COVERED')],'Đối tượng cần xem xét phạm vi',collapse=True)
    fig,axes=plt.subplots(1,2,figsize=(13,5.2))
    for key,g in report['metric'].items():
        layer=report['elements'][key].get('tags',{}).get('aeroway')
        _draw_geometry(axes[0],g,LAYER_COLORS.get(layer,'gray'),width=1.2,fill=layer=='apron')
    for row in scope.itertuples():
        if row.object_key in report['metric']:
            _draw_geometry(axes[1],report['metric'][row.object_key],SCOPE_COLORS[row.scope_class],width=1.4)
    _draw_geometry(axes[1],report['metric'][report['roi_key']],'#111827',width=1.5)
    _map_axes(axes[0],'Sáu lớp không gian trong snapshot')
    _map_axes(axes[1],'Phạm vi so với OSM aerodrome ROI')
    axes[0].legend(handles=[Line2D([],[],color=c,label=k) for k,c in LAYER_COLORS.items()],fontsize=7,loc='lower right')
    axes[1].legend(handles=[Line2D([],[],color=c,label=k) for k,c in SCOPE_COLORS.items() if k!='NOT_EVALUATED'],fontsize=7,loc='lower right')
    _save_map(fig,output_dir,'vvnb_eda_scope_20261215_v1.png')


def _components(g,types):
    if g.geom_type in types: return [g]
    return [p for child in getattr(g,'geoms',[]) for p in _components(child,types)]


def _pair_metadata(a,b,elements):
    ea,eb=elements[a],elements[b];ta,tb=ea.get('tags',{}),eb.get('tags',{})
    return {'object_a':a,'object_b':b,'layer_pair':' / '.join(sorted([ta.get('aeroway',''),tb.get('aeroway','')])),
            'ref_a':ta.get('ref'),'ref_b':tb.get('ref'),
            'disused_a':ta.get('disused','not_tagged'),'disused_b':tb.get('disused','not_tagged')}


def inspect_spatial_relations(dataset, geometry_report):
    """Inspect equal geometries and line intersections in original lon/lat, without edits."""
    elements,source,metric=_spatial_context(dataset,geometry_report)
    project=Transformer.from_crs(4326,32648,always_xy=True).transform
    equal_rows=[];intersections=[];point_rows=[];overlap_geometries=[]
    for a,b in combinations(sorted(source),2):
        ga,gb=source[a],source[b]
        if not ga.intersects(gb): continue
        info=_pair_metadata(a,b,elements)
        if ga.equals(gb): equal_rows.append({**info,'geometry_type':ga.geom_type})
        if ga.geom_type!='LineString' or gb.geom_type!='LineString': continue
        intersection=ga.intersection(gb)
        lines=_components(intersection,{'LineString','LinearRing'})
        points=_components(intersection,{'Point'})
        overlap=sum(transform_geometry(line,project,interleaved=False).length for line in lines)
        ea,eb=elements[a],elements[b]
        shared=set(ea.get('nodes',[])) & set(eb.get('nodes',[]))
        shared_xy_a={n:xy for n,xy in zip(ea.get('nodes',[]),ga.coords) if n in shared}
        shared_xy_b={n:xy for n,xy in zip(eb.get('nodes',[]),gb.coords) if n in shared}
        with_shared=0
        for point in points:
            ids=[n for n in sorted(shared) if shared_xy_a.get(n)==shared_xy_b.get(n)
                 and point.equals(Point(shared_xy_a[n]))]
            evidence='SHARED_NODE_AT_POINT' if ids else 'NO_SHARED_NODE_AT_POINT'
            with_shared+=bool(ids)
            point_rows.append({**info,'lon':point.x,'lat':point.y,'evidence':evidence,
                               'shared_node_ids_at_point':','.join(map(str,ids))})
        intersections.append({**info,'intersection_type':intersection.geom_type,
                              'overlap_length_m':overlap,'point_count':len(points),
                              'points_with_shared_node':with_shared,'points_without_shared_node':len(points)-with_shared,
                              'shared_node_ids_anywhere':','.join(map(str,sorted(shared)))})
        if lines: overlap_geometries.extend(lines)
    base=['object_a','object_b','layer_pair','ref_a','ref_b','disused_a','disused_b']
    equal=pd.DataFrame(equal_rows,columns=base+['geometry_type'])
    pairs=pd.DataFrame(intersections,columns=base+['intersection_type','overlap_length_m','point_count',
        'points_with_shared_node','points_without_shared_node','shared_node_ids_anywhere'])
    points=pd.DataFrame(point_rows,columns=base+['lon','lat','evidence','shared_node_ids_at_point'])
    return {'equal':equal,'pairs':pairs,'points':points,'overlap_geometries':overlap_geometries,
            'elements':elements,'source':source,'metric':metric}


def show_spatial_relations(report,output_dir=None):
    pairs,points=report['pairs'],report['points']
    overlap=pairs[pairs.overlap_length_m.gt(0)]
    cards([('Cặp geometry bằng nhau',len(report['equal'])),('Cặp đường giao nhau',len(pairs)),
           ('Cặp có đoạn chồng',len(overlap)),('Sự kiện điểm, có chung node',int(points.evidence.eq('SHARED_NODE_AT_POINT').sum())),
           ('Sự kiện điểm, chưa có chung node',int(points.evidence.eq('NO_SHARED_NODE_AT_POINT').sum()))])
    table(report['equal'],'Geometry bằng nhau về không gian — kể cả ngược chiều/khác mật độ đỉnh')
    summary=pairs.groupby('layer_pair').agg(intersecting_pairs=('object_a','size'),
        overlap_pairs=('overlap_length_m',lambda s:int(s.gt(0).sum())),
        points_with_shared_node=('points_with_shared_node','sum'),
        points_without_shared_node=('points_without_shared_node','sum')).reset_index()
    table(summary,'Quan hệ đường theo từng cặp lớp')
    table(overlap.round({'overlap_length_m':4}),'Các cặp đường có phần chồng lặp',collapse=True)
    table(points[points.evidence.eq('NO_SHARED_NODE_AT_POINT')],'Điểm giao cần đối chiếu node nguồn',collapse=True)
    table(pairs,'Toàn bộ cặp đường giao nhau và bằng chứng node',collapse=True)
    fig,axes=plt.subplots(1,2,figsize=(13,5.2))
    for ax in axes:
        for key,g in report['metric'].items():
            if g.geom_type=='LineString': _draw_geometry(ax,g,'#b3bac2',width=.7,alpha=.7)
    project=Transformer.from_crs(4326,32648,always_xy=True).transform
    for g in report['overlap_geometries']: _draw_geometry(axes[0],transform_geometry(g,project,interleaved=False),'#cc4242',width=3)
    for evidence,color in [('SHARED_NODE_AT_POINT','#397bb5'),('NO_SHARED_NODE_AT_POINT','#d88d28')]:
        subset=points[points.evidence.eq(evidence)]
        if len(subset):
            x,y=project(subset.lon.to_numpy(),subset.lat.to_numpy());axes[1].scatter(x,y,c=color,s=14,label=evidence,zorder=5)
    _map_axes(axes[0],f'Đoạn chồng lặp: {len(overlap)} cặp')
    _map_axes(axes[1],'Điểm giao và bằng chứng chung OSM node')
    axes[1].legend(fontsize=6,loc='lower right')
    _save_map(fig,output_dir,'vvnb_eda_relations_20261215_v1.png')


def _proximity_evidence(source_id,target_ids,same_position):
    if source_id is not None and source_id in target_ids:
        return 'SHARED_NODE'
    return 'SAME_POSITION_NO_SHARED_NODE' if same_position else 'NEAR_NO_SHARED_NODE'


def inspect_endpoint_proximity(dataset,geometry_report,thresholds=(1.,3.,5.)):
    """Enumerate endpoint pairs and endpoint-to-interior events, never snap/connect."""
    thresholds=tuple(sorted(set(float(x) for x in thresholds)))
    if not thresholds or any(not math.isfinite(x) or x<=0 for x in thresholds):
        raise ValueError('Thresholds must be finite positive distances in metres.')
    elements,source,metric=_spatial_context(dataset,geometry_report)
    lines={k:g for k,g in metric.items() if g.geom_type=='LineString'}
    endpoints=[]
    for key,g in lines.items():
        refs=elements[key].get('nodes',[]);coords=list(source[key].coords)
        for label,i in [('start',0),('end',-1)]:
            endpoints.append({'object_key':key,'endpoint':label,'node_id':refs[i] if len(refs)==len(coords) else None,
                              'source_xy':coords[i],'point':Point(g.coords[i])})
    ee=[];el=[];maximum=thresholds[-1]
    for a,b in combinations(endpoints,2):
        if a['object_key']==b['object_key']: continue
        distance=a['point'].distance(b['point'])
        if distance>maximum: continue
        same=a['source_xy']==b['source_xy']
        evidence=_proximity_evidence(a['node_id'],[b['node_id']] if b['node_id'] is not None else [],same)
        if evidence=='SHARED_NODE' and not same: evidence='SHARED_NODE_COORD_MISMATCH'
        ee.append({**_pair_metadata(a['object_key'],b['object_key'],elements),
            'endpoint_a':a['endpoint'],'endpoint_b':b['endpoint'],'node_a':a['node_id'],'node_b':b['node_id'],
            'distance_m':distance,'evidence':evidence,'x_a':a['point'].x,'y_a':a['point'].y,
            'x_b':b['point'].x,'y_b':b['point'].y})
    for ep in endpoints:
        for target,g in lines.items():
            if target==ep['object_key']: continue
            distance=ep['point'].distance(g)
            if distance>maximum: continue
            along=g.project(ep['point'])
            # Numerics only: exclude projection onto target endpoints. These are EE events.
            if along<=1e-7 or g.length-along<=1e-7: continue
            nearest=g.interpolate(along)
            evidence=_proximity_evidence(ep['node_id'],elements[target].get('nodes',[]),
                source[target].covers(Point(ep['source_xy'])))
            if evidence=='SHARED_NODE':
                xy=[p for n,p in zip(elements[target].get('nodes',[]),source[target].coords) if n==ep['node_id']]
                if ep['source_xy'] not in xy: evidence='SHARED_NODE_COORD_MISMATCH'
            el.append({**_pair_metadata(ep['object_key'],target,elements),
                'endpoint_a':ep['endpoint'],'node_a':ep['node_id'],'distance_m':distance,'evidence':evidence,
                'x_a':ep['point'].x,'y_a':ep['point'].y,'x_b':nearest.x,'y_b':nearest.y})
    base=['object_a','object_b','layer_pair','ref_a','ref_b','disused_a','disused_b']
    ee=pd.DataFrame(ee,columns=base+['endpoint_a','endpoint_b','node_a','node_b','distance_m','evidence','x_a','y_a','x_b','y_b'])
    el=pd.DataFrame(el,columns=base+['endpoint_a','node_a','distance_m','evidence','x_a','y_a','x_b','y_b'])
    processed=[]
    for frame,prefix in [(ee,'EE'),(el,'EL')]:
        frame=frame.sort_values(['distance_m','object_a','object_b','endpoint_a']).reset_index(drop=True)
        frame.insert(0,'event_id',[f'{prefix}{i:03d}' for i in range(1,len(frame)+1)])
        processed.append(frame)
    ee,el=processed
    summary=[]
    for threshold in thresholds:
        for label,frame in [('endpoint_endpoint',ee),('endpoint_line_interior',el)]:
            sub=frame[frame.distance_m.le(threshold)]
            summary.append({'threshold_m':threshold,'event_type':label,'all_events':len(sub),
                'shared_node_events':int(sub.evidence.eq('SHARED_NODE').sum()),
                'same_position_no_shared_node':int(sub.evidence.eq('SAME_POSITION_NO_SHARED_NODE').sum()),
                'near_no_shared_node':int(sub.evidence.eq('NEAR_NO_SHARED_NODE').sum()),
                'shared_node_coord_mismatch':int(sub.evidence.eq('SHARED_NODE_COORD_MISMATCH').sum()),
                'candidate_events':int(sub.evidence.ne('SHARED_NODE').sum())})
    return {'endpoint_pairs':ee,'endpoint_line':el,'summary':pd.DataFrame(summary),
            'thresholds':thresholds,'metric':metric,'elements':elements,'line_count':len(lines)}


def show_endpoint_proximity(report,output_dir=None):
    ee,el,summary=report['endpoint_pairs'],report['endpoint_line'],report['summary']
    candidates=[f[f.evidence.ne('SHARED_NODE')] for f in (ee,el)]
    cards([('Đường khảo sát',report['line_count']),('EE ứng viên ở ngưỡng lớn nhất',len(candidates[0])),
           ('EL ứng viên ở ngưỡng lớn nhất',len(candidates[1])),('Ngưỡng (m)',' / '.join(f'{x:g}' for x in report['thresholds']))])
    table(summary,'Độ nhạy khoảng cách — số sự kiện, không phải số chỗ đứt mạng')
    for label,frame in [('Đầu–đầu (EE)',ee),('Đầu–phần giữa đường (EL)',el)]:
        cols=[c for c in frame.columns if c not in ('x_a','y_a','x_b','y_b')]
        table(frame[frame.evidence.ne('SHARED_NODE')][cols].round({'distance_m':6}),label+' — ứng viên cần xem xét',collapse=True)
        table(frame[frame.evidence.eq('SHARED_NODE')][cols].round({'distance_m':6}),label+' — đã có chung node nguồn',collapse=True)
    fig,axes=plt.subplots(1,3,figsize=(15,4.5))
    summary.pivot(index='threshold_m',columns='event_type',values='candidate_events').plot.bar(
        ax=axes[0],color=['#397bb5','#d88d28'],rot=0)
    axes[0].set(title='Ứng viên theo ngưỡng khảo sát',xlabel='Ngưỡng khoảng cách (m)',ylabel='Sự kiện chưa có chung node / lệch tọa độ')
    axes[0].legend(['Đầu–đầu','Đầu–giữa đường'],fontsize=7)
    for ax,frame,label in zip(axes[1:],candidates,['EE','EL']):
        if frame.empty:
            ax.text(.5,.5,'Không có ứng viên',ha='center',va='center',transform=ax.transAxes);ax.set_axis_off();continue
        row=frame.iloc[0];cx=(row.x_a+row.x_b)/2;cy=(row.y_a+row.y_b)/2
        for key,g in report['metric'].items():
            if g.geom_type=='LineString': _draw_geometry(ax,g,'#c2c8ce',width=.7)
        for key,color in [(row.object_a,'#397bb5'),(row.object_b,'#d88d28')]:
            _draw_geometry(ax,report['metric'][key],color,width=2)
        ax.plot([row.x_a,row.x_b],[row.y_a,row.y_b],'r--',lw=1)
        ax.scatter([row.x_a,row.x_b],[row.y_a,row.y_b],c=['#397bb5','#d88d28'],s=45,zorder=5)
        ax.set_xlim(cx-18,cx+18);ax.set_ylim(cy-18,cy+18)
        _map_axes(ax,f'{row.event_id} · {label} · {row.distance_m:.3f} m')
        ax.text(.02,.02,f'{row.object_a}\n{row.object_b}',transform=ax.transAxes,fontsize=7,
                bbox={'facecolor':'white','alpha':.85,'edgecolor':'none'})
    _save_map(fig,output_dir,'vvnb_eda_proximity_20261215_v1.png')


def summarize_spatial_findings(scope_report,relations_report,proximity_report):
    scope=scope_report['scope'];pairs=relations_report['pairs'];points=relations_report['points']
    maximum=proximity_report['summary'].threshold_m.max()
    at_max=proximity_report['summary'][proximity_report['summary'].threshold_m.eq(maximum)]
    return pd.DataFrame([
        {'Chủ đề':'Phạm vi OSM','Ghi nhận':f"{int(scope.scope_class.eq('COVERED').sum())} covered; {int(scope.scope_class.eq('BOUNDARY_INTERSECTION').sum())} giao/chạm biên; {int(scope.scope_class.eq('OUTSIDE').sum())} ngoài",
         'Hướng cần thảo luận':'Xem từng OSM ID và ngữ nghĩa ROI; chưa clip hoặc loại.'},
        {'Chủ đề':'Geometry bằng nhau','Ghi nhận':f"{len(relations_report['equal'])} cặp",
         'Hướng cần thảo luận':'Đối chiếu tags/chức năng trước khi đề xuất gộp hoặc loại.'},
        {'Chủ đề':'Đường chồng lặp','Ghi nhận':f"{int(pairs.overlap_length_m.gt(0).sum())} cặp",
         'Hướng cần thảo luận':'Xem độ dài phần chồng và nguồn; không tự tách.'},
        {'Chủ đề':'Điểm giao chưa có chung node','Ghi nhận':f"{int(points.evidence.eq('NO_SHARED_NODE_AT_POINT').sum())} sự kiện theo cặp",
         'Hướng cần thảo luận':'Kiểm tra node/geometry tại vị trí, không mặc định kết nối hoặc đứt mạng.'},
        {'Chủ đề':f'Gần nhau ở {maximum:g} m','Ghi nhận':'; '.join(f"{r.event_type}: {r.candidate_events} ứng viên" for r in at_max.itertuples()),
         'Hướng cần thảo luận':'Đọc độ nhạy 1/3/5 m và bằng chứng ID; chưa chọn ngưỡng snap.'},
    ])
