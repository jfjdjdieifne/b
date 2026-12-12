import unittest
from video_engine.timeline import Timeline,Clip,Edit
class TimelineTests(unittest.TestCase):
    def test_motivated_continuity_transition(self):
        t=Timeline(); t.add_clip(Clip("a","a.mp4",0,5,0)); t.add_clip(Clip("b","b.mp4",0,5,4))
        t.add_edit(Edit("match_move","a","b",1,"camera movement carries into next space",("screen_direction","camera_vector")))
        self.assertEqual(t.validate(),[])
    def test_rejects_unmotivated_transition(self):
        t=Timeline(); t.add_clip(Clip("a","a.mp4",0,5,0)); t.add_clip(Clip("b","b.mp4",0,5,5))
        with self.assertRaises(ValueError): t.add_edit(Edit("cut","a","b",0,""))
if __name__=="__main__": unittest.main()
