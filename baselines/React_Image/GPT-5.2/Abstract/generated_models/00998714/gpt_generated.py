import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # ---- Parameters ----
        side = 60.0                 # triangle side length
        cut_diam = (2.0 / 3.0) * side
        cut_r = cut_diam / 2.0
        thickness = 12.0            # extrusion height
    
        # Equilateral triangle geometry (pointing down)
        h = side * math.sqrt(3) / 2.0
    
        # Vertices: apex down
        p_bottom = (0.0, -2.0 * h / 3.0)
        p_left   = (-side / 2.0,  h / 3.0)
        p_right  = ( side / 2.0,  h / 3.0)
    
        cx, cy = p_bottom
    
        # Build a 2D sketch: triangle minus semicircle
        s = (
            cq.Sketch()
            .polygon([p_bottom, p_left, p_right])                # add triangle
            # subtract a circle then clip it to its lower half with a rectangle
            .circle(cut_r, mode="s").moved(cx, cy)               # (placeholder; moved applied below)
        )
    
        # CadQuery Sketch.moved() returns a moved sketch, but we need the circle centered at (cx,cy)
        # More direct: construct subtractive geometry with face() boolean using moved sketches.
        tri_sk = cq.Sketch().polygon([p_bottom, p_left, p_right])
    
        # Full circle centered at bottom apex
        circ_sk = cq.Sketch().circle(cut_r).moved(cx, cy, 0)
    
        # Rectangle to keep only the lower half of the circle (y <= cy + cut_r)
        # We'll intersect circle with a big rectangle that covers below the chord line.
        big = 10 * side
        keep_lower = (
            cq.Sketch()
            .rect(big, big)
            .moved(0, cy + cut_r - big / 2.0, 0)  # top of rect at y = cy + cut_r
        )
    
        semi_sk = circ_sk.face(keep_lower, mode="i")  # semicircle face as intersection
    
        final_sk = tri_sk.face(semi_sk, mode="s")     # subtract semicircle from triangle
    
        result = cq.Workplane("XY").placeSketch(final_sk).extrude(thickness)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00998714/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00998714/gpt_generated.step')
