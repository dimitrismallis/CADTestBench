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
        # --- Parameters (mm) ---
        H = 60.0
        W = 40.0
        stroke = 10.0
        depth = 8.0
    
        # Bowl placement (top-right)
        bowl_bottom = H / 2.0 + 5.0
        bowl_top = H
        bowl_h = bowl_top - bowl_bottom
        bowl_outer_r = bowl_h / 2.0
        bowl_inner_r = max(2.0, bowl_outer_r - stroke * 0.65)
    
        bowl_cx = stroke + (W - stroke) * 0.55
        bowl_cy = bowl_bottom + bowl_h / 2.0
    
        # Diagonal leg polygon
        leg_pts = [
            (stroke, H / 2.0 - 3.0),
            (stroke + stroke * 0.9, H / 2.0 - 3.0),
            (W, 0.0),
            (W - stroke * 0.9, 0.0),
        ]
    
        # Build a single 2D "R" profile using Sketch (add/subtract)
        sk = (
            cq.Sketch()
            # Left stem
            .rect(stroke, H, mode="a").moved(cq.Location(cq.Vector(stroke/2.0, H/2.0, 0)))
            # Top bar (right of stem)
            .rect(W - stroke, stroke, mode="a").moved(cq.Location(cq.Vector((stroke + W)/2.0, H - stroke/2.0, 0)))
            # Outer bowl: circle + rectangle to square off to the right
            .circle(bowl_outer_r, mode="a").moved(cq.Location(cq.Vector(bowl_cx, bowl_cy, 0)))
            .rect(W - stroke, 2.0 * bowl_outer_r, mode="a").moved(cq.Location(cq.Vector(stroke + (W - stroke)/2.0, bowl_cy, 0)))
            # Inner bowl counter: circle + smaller rectangle (subtract)
            .circle(bowl_inner_r, mode="s").moved(cq.Location(cq.Vector(bowl_cx, bowl_cy, 0)))
            .rect(W - stroke - stroke*0.3, 2.0 * bowl_inner_r, mode="s").moved(
                cq.Location(cq.Vector(stroke + (W - stroke)/2.0, bowl_cy, 0))
            )
            # Diagonal leg (add)
            .polygon(leg_pts, mode="a")
        )
    
        result = cq.Workplane("XY").placeSketch(sk).extrude(depth)
    
        # Small fillet for aesthetics
        result = result.edges("|Z").fillet(1.0)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00520638/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00520638/gpt_generated.step')
