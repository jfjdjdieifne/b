import unittest
from video_engine.models import ProductionJob, Shot, Transition
from video_engine.continuity import validate_job

class ContinuityTests(unittest.TestCase):
    def test_valid_handoff(self):
        a=Shot("a","b1","reveal","three_d","s1",continuity_out="camera tracks right",transition_out=Transition("match_move","continue camera move","b","camera tracks right"))
        b=Shot("b","b2","consequence","archive","s2",continuity_in="camera tracks right")
        self.assertEqual(validate_job(ProductionJob("job","title","en",shots=[a,b])),[])
    def test_mismatched_handoff_rejected(self):
        a=Shot("a","b1","reveal","three_d","s1",continuity_out="left",transition_out=Transition("match_move","same move","b"))
        b=Shot("b","b2","result","archive","s2",continuity_in="right")
        self.assertTrue(any("mismatch" in e for e in validate_job(ProductionJob("job","title","en",shots=[a,b]))))
    def test_cycle_rejected(self):
        a=Shot("a","b1","a","three_d","s",transition_out=Transition("match","loop","b"),continuity_out="x")
        b=Shot("b","b2","b","three_d","s",transition_out=Transition("match","loop","a"),continuity_in="x",continuity_out="x")
        self.assertTrue(any("cycle" in e for e in validate_job(ProductionJob("job","title","en",shots=[a,b]))))

if __name__=="__main__": unittest.main()
