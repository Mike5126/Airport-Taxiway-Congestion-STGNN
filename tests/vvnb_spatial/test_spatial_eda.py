"""Small synthetic fixtures for the read-only EDA 4–5 classifications."""
import unittest
from copy import deepcopy

from pyproj import Transformer
from shapely.geometry import LineString, Point, Polygon
from src.preprocessing.vvnb_spatial import eda


def line_fixture(specs):
    """Build short metre-based examples near VVNB, with explicit source node IDs."""
    inverse = Transformer.from_crs(32648,4326,always_xy=True).transform
    elements=[];geometries={}
    for number,(coords,nodes) in enumerate(specs,1):
        xy=[inverse(580000+x,2346000+y) for x,y in coords]
        elements.append({'type':'way','id':number,'nodes':nodes,'tags':{'aeroway':'taxiway'},
                         'geometry':[{'lon':x,'lat':y} for x,y in xy]})
        geometries[f'way/{number}']=LineString(xy)
    return {'elements':elements,'layers':['taxiway']},{'geometries':geometries}


class SpatialEDATest(unittest.TestCase):
    def test_scope_includes_boundary_and_does_not_drop_unknown(self):
        roi=Polygon([(105,21),(105.01,21),(105.01,21.01),(105,21.01),(105,21)])
        shapes={'relation/20136775':roi,'node/1':Point(105,21),
                'way/2':LineString([(105.005,21.005),(105.02,21.005)]),
                'node/3':Point(105.03,21.03)}
        elements=[{'type':'relation','id':20136775,'tags':{'aeroway':'aerodrome'}}]
        for kind,number in [('node',1),('way',2),('node',3),('way',4)]:
            elements.append({'type':kind,'id':number,'tags':{'aeroway':'taxiway'}})
        dataset={'elements':elements,'layers':['taxiway','aerodrome']}
        result=eda.inspect_spatial_scope(dataset,{'geometries':shapes})
        actual=result['scope'].set_index('object_key').scope_class.to_dict()
        self.assertEqual(actual,{'node/1':'COVERED','way/2':'BOUNDARY_INTERSECTION',
                                 'node/3':'OUTSIDE','way/4':'NOT_EVALUATED'})

    def test_reversed_equal_line_is_overlap_not_point_crossing(self):
        dataset,geometry=line_fixture([
            ([(0,0),(10,0)],[1,2]), ([(10,0),(0,0)],[2,1])])
        result=eda.inspect_spatial_relations(dataset,geometry)
        self.assertEqual(len(result['equal']),1)
        self.assertGreater(result['pairs'].overlap_length_m.iloc[0],9.9)
        self.assertEqual(len(result['points']),0)

    def test_shared_node_elsewhere_does_not_explain_every_intersection(self):
        def way(number,xy,nodes):
            coords=[(105+x*.001,21+y*.001) for x,y in xy]
            return {'type':'way','id':number,'nodes':nodes,'tags':{'aeroway':'taxiway'}},LineString(coords)
        a,ga=way(1,[(-2,0),(2,0),(2,2)],[10,11,12])
        b,gb=way(2,[(-2,0),(0,-1),(0,1)],[10,20,21])
        result=eda.inspect_spatial_relations({'elements':[a,b]},
            {'geometries':{'way/1':ga,'way/2':gb}})
        self.assertEqual(result['points'].evidence.value_counts().to_dict(),
                         {'SHARED_NODE_AT_POINT':1,'NO_SHARED_NODE_AT_POINT':1})

    def test_proximity_thresholds_are_nested_and_data_unchanged(self):
        dataset,geometry=line_fixture([
            ([(0,0),(10,0)],[1,2]), ([(10,.5),(20,.5)],[3,4])])
        before=deepcopy(dataset)
        result=eda.inspect_endpoint_proximity(dataset,geometry)
        counts=result['summary'].query("event_type == 'endpoint_endpoint'").candidate_events.tolist()
        self.assertEqual(counts,[1,1,1])
        self.assertEqual(dataset,before)
        self.assertEqual(len(result['endpoint_pairs']),1)  # unordered EE pair, not doubled
        self.assertEqual(len(result['endpoint_line']),0)  # nearest target endpoints excluded

    def test_endpoint_to_interior_is_separate_from_endpoint_pairs(self):
        dataset,geometry=line_fixture([
            ([(0,0),(10,0)],[1,2]), ([(5,.5),(5,10)],[3,4])])
        result=eda.inspect_endpoint_proximity(dataset,geometry)
        self.assertEqual(len(result['endpoint_pairs']),0)
        self.assertEqual(len(result['endpoint_line']),1)
        self.assertEqual(result['endpoint_line'].object_a.iloc[0],'way/2')
        self.assertAlmostEqual(result['endpoint_line'].distance_m.iloc[0],.5,places=5)

    def test_same_coordinates_with_different_ids_are_not_shared_node(self):
        dataset,geometry=line_fixture([
            ([(0,0),(10,0)],[1,2]), ([(10,0),(20,0)],[3,4])])
        result=eda.inspect_endpoint_proximity(dataset,geometry)
        self.assertEqual(result['endpoint_pairs'].evidence.tolist(),['SAME_POSITION_NO_SHARED_NODE'])
        self.assertEqual(result['summary'].query("event_type == 'endpoint_endpoint'").candidate_events.tolist(),[1,1,1])

    def test_shared_endpoint_is_reported_but_not_counted_as_uncertain(self):
        dataset,geometry=line_fixture([
            ([(0,0),(10,0)],[1,2]), ([(10,0),(20,0)],[2,3])])
        result=eda.inspect_endpoint_proximity(dataset,geometry)
        self.assertEqual(result['endpoint_pairs'].evidence.tolist(),['SHARED_NODE'])
        self.assertFalse(result['summary'].candidate_events.any())


if __name__=='__main__':
    unittest.main()
