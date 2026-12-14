"""Text-registered match cut for 2.5D/2D explainer scenes.

A text match cut is NOT a generic crossfade, wipe, or unrelated-word morph. The
outgoing and incoming cue share a screen-space anchor (usually the same word or
year). Their text layers are registered to one normalized box; scene material
changes underneath while the type remains legible. The incoming reveal can be a
semantic directional wipe. This module receives already-rendered backgrounds
and transparent text/evidence layers so it never needs to OCR source imagery.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Tuple
import math
from PIL import Image, ImageChops, ImageFilter

Box = Tuple[float, float, float, float]  # normalized x,y,w,h, top-left origin

@dataclass(frozen=True)
class MatchSpec:
    source_text: str
    target_text: str
    anchor_box: Box = (0.34, 0.34, 0.32, 0.24)
    direction: Tuple[float, float] = (1.0, 0.0)
    edge_softness_px: float = 28.0
    text_lock_start: float = 0.38
    text_lock_end: float = 0.64
    exact_text_required: bool = True
    semantic_link: str = ""
    min_shape_iou: float = 0.72


def alpha_bbox(layer: Image.Image):
    """Return nontransparent bbox; reject empty/invalid layers."""
    a = layer.convert('RGBA').getchannel('A')
    bbox = a.getbbox()
    if bbox is None:
        raise ValueError('text/evidence layer has no visible alpha pixels')
    return bbox


def _to_canvas(layer: Image.Image, size, anchor_box: Box) -> Image.Image:
    """Fit a transparent layer into a normalized screen-space anchor box."""
    W, H = size; x, y, w, h = anchor_box
    if not (0 <= x < 1 and 0 <= y < 1 and 0 < w <= 1 and 0 < h <= 1 and x+w <= 1 and y+h <= 1):
        raise ValueError(f'anchor_box must be normalized and inside frame: {anchor_box}')
    src = layer.convert('RGBA'); bb = alpha_bbox(src); glyph = src.crop(bb)
    target_w=max(1,round(W*w)); target_h=max(1,round(H*h))
    # Preserve glyph proportions. Contain, never stretch a word to force a match.
    scale=min(target_w/glyph.width,target_h/glyph.height)
    rw=max(1,round(glyph.width*scale)); rh=max(1,round(glyph.height*scale))
    glyph=glyph.resize((rw,rh),Image.Resampling.LANCZOS)
    out=Image.new('RGBA',size,(0,0,0,0))
    cx=round(W*(x+w/2)); cy=round(H*(y+h/2))
    out.alpha_composite(glyph,(cx-rw//2,cy-rh//2))
    return out


def _mask_iou(a: Image.Image,b: Image.Image, threshold=16) -> float:
    aa=a.getchannel('A').point(lambda v:255 if v>=threshold else 0)
    bb=b.getchannel('A').point(lambda v:255 if v>=threshold else 0)
    inter=ImageChops.multiply(aa,bb).getbbox()
    # pixel-count IoU (not bbox IoU)
    import numpy as np
    x=np.asarray(aa,dtype=np.uint8)>0; y=np.asarray(bb,dtype=np.uint8)>0
    union=np.logical_or(x,y).sum()
    return float(np.logical_and(x,y).sum()/union) if union else 0.0


def validate_spec(spec: MatchSpec):
    if spec.exact_text_required and spec.source_text.strip().casefold()!=spec.target_text.strip().casefold():
        raise ValueError('exact text match required: source_text and target_text must be identical')
    if not spec.semantic_link.strip():
        raise ValueError('semantic_link is required; explain why the text carries into the next shot')
    if spec.text_lock_end <= spec.text_lock_start:
        raise ValueError('text lock interval must have positive duration')
    if len(spec.direction)!=2 or math.hypot(*spec.direction)<1e-6:
        raise ValueError('direction must be a non-zero 2D vector')


def _wipe_mask(size, progress: float, direction=(1.0,0.0), softness_px=28.0) -> Image.Image:
    """Soft directional reveal; progress=0 source, 1 target. 2D vector is screen direction."""
    import numpy as np
    W,H=size; dx,dy=direction; norm=math.hypot(dx,dy); dx/=norm; dy/=norm
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    # Project pixels to a normalized [0,1] coordinate along the wipe direction.
    corners=[(0,0),(W-1,0),(0,H-1),(W-1,H-1)]
    vals=[x*dx+y*dy for x,y in corners]; lo,hi=min(vals),max(vals)
    coord=(xx*dx+yy*dy-lo)/max(1e-6,(hi-lo))
    edge=float(progress)
    soft=max(1.0,softness_px)/max(1.0,(hi-lo))
    a=np.clip((coord-(edge-soft))/(2*soft),0,1)
    a=a*a*(3-2*a)
    return Image.fromarray(np.uint8(a*255),'L')


def render_text_match_cut(outgoing_bg: Image.Image, incoming_bg: Image.Image,
                          outgoing_text: Image.Image, incoming_text: Image.Image,
                          progress: float, spec: MatchSpec) -> Image.Image:
    """Render one frame of a registered text-match transition.

    Inputs: same-size RGB/RGBA backgrounds; transparent RGBA text/evidence layers;
    progress in [0,1]. Text is kept inside one shared anchor box, preventing the
    characteristic 1-frame jump at the cut. Background travels in `direction`.
    The two text materials crossfade only in the lock window. The word strings
    must match unless exact_text_required=False (then use only for documented
    morphs and still pass the shape-overlap gate).
    """
    validate_spec(spec)
    if not 0<=progress<=1: raise ValueError('progress must be in [0,1]')
    if outgoing_bg.size!=incoming_bg.size: raise ValueError('background sizes differ')
    size=outgoing_bg.size
    a=_to_canvas(outgoing_text,size,spec.anchor_box); b=_to_canvas(incoming_text,size,spec.anchor_box)
    iou=_mask_iou(a,b)
    if iou < spec.min_shape_iou:
        raise ValueError(f'text shapes do not register (IoU {iou:.3f} < {spec.min_shape_iou:.3f}); change type/anchor or use a designed morph')
    mask=_wipe_mask(size,progress,spec.direction,spec.edge_softness_px)
    bg=Image.composite(incoming_bg.convert('RGB'),outgoing_bg.convert('RGB'),mask).convert('RGBA')
    # Keep a crisp matched glyph at the handoff. Ease only the text surface/material.
    if progress<=spec.text_lock_start: q=0.0
    elif progress>=spec.text_lock_end: q=1.0
    else:
        u=(progress-spec.text_lock_start)/(spec.text_lock_end-spec.text_lock_start)
        q=u*u*(3-2*u)
    txt=Image.blend(a,b,q)
    bg.alpha_composite(txt)
    return bg.convert('RGB')


def make_match_spec(text, anchor_box=(0.34,0.34,0.32,0.24), direction=(1,0), semantic_link='', **kwargs):
    """Convenience constructor for the standard identical-word match cut."""
    return MatchSpec(source_text=text,target_text=text,anchor_box=anchor_box,direction=direction,semantic_link=semantic_link,**kwargs)
