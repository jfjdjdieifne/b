import unittest
from PIL import Image, ImageDraw, ImageFont
from engine.gold.text_match_cut import MatchSpec, make_match_spec, render_text_match_cut, _to_canvas, _mask_iou

class TextMatchCutTests(unittest.TestCase):
    def setUp(self):
        self.size=(640,360)
        self.bg0=Image.new('RGB',self.size,(20,50,70)); ImageDraw.Draw(self.bg0).line((0,280,640,80),fill=(50,180,220),width=6)
        self.bg1=Image.new('RGB',self.size,(94,35,25)); ImageDraw.Draw(self.bg1).line((0,80,640,280),fill=(255,176,55),width=7)
        try: f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',72)
        except OSError: f=ImageFont.load_default()
        self.ta=Image.new('RGBA',(400,120),(0,0,0,0)); ImageDraw.Draw(self.ta).text((8,10),'BORDER',font=f,fill=(245,250,250,255))
        self.tb=Image.new('RGBA',(400,120),(0,0,0,0)); ImageDraw.Draw(self.tb).text((8,10),'BORDER',font=f,fill=(255,205,80,255))
        self.spec=make_match_spec('BORDER',anchor_box=(.26,.34,.48,.32),semantic_link='A border remains the same geographic line while the scene moves from atlas to archive.')

    def test_composite_has_expected_size_and_rgb(self):
        out=render_text_match_cut(self.bg0,self.bg1,self.ta,self.tb,.5,self.spec)
        self.assertEqual(out.size,self.size); self.assertEqual(out.mode,'RGB')

    def test_anchor_registers_layers(self):
        a=_to_canvas(self.ta,self.size,self.spec.anchor_box); b=_to_canvas(self.tb,self.size,self.spec.anchor_box)
        self.assertGreaterEqual(_mask_iou(a,b),self.spec.min_shape_iou)

    def test_exact_text_rejects_mismatch(self):
        spec=MatchSpec(source_text='BORDER',target_text='BATTLE',semantic_link='not an exact text lock')
        with self.assertRaisesRegex(ValueError,'identical'):
            render_text_match_cut(self.bg0,self.bg1,self.ta,self.tb,.5,spec)

    def test_semantic_link_required(self):
        spec=MatchSpec(source_text='BORDER',target_text='BORDER')
        with self.assertRaisesRegex(ValueError,'semantic_link'):
            render_text_match_cut(self.bg0,self.bg1,self.ta,self.tb,.5,spec)

    def test_progress_bounds(self):
        with self.assertRaisesRegex(ValueError,'progress'):
            render_text_match_cut(self.bg0,self.bg1,self.ta,self.tb,1.1,self.spec)

if __name__=='__main__': unittest.main()
