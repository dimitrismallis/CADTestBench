import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    from cadquery import selectors
    
    def create_cad() -> cq.Workplane:
        # --- Given dimensions (units as provided) ---
        base_width  = 0.440093   # X
        base_length = 0.143395   # Y
        base_depth  = 0.143395   # Z
    
        wall_outer_w = base_width
        wall_outer_l = base_length
    
        # Prompt-provided inner dims (note: inner "length" > outer in the prompt; clamp to remain valid)
        inner_w_req = 0.382387
        inner_l_req = 0.721321
    
        # Ensure inner rectangle is smaller than outer rectangle to form a wall ring
        eps = 1e-4
        inner_w = min(inner_w_req, wall_outer_w - eps)
        inner_l = min(inner_l_req, wall_outer_l - eps)
    
        wall_height = 0.131228
        inside_fillet_r = 0.017381
    
        # --- Build base ---
        result = (
            cq.Workplane("XY")
            .rect(base_width, base_length)
            .extrude(base_depth)
        )
    
        # --- Build walls (rectangular ring) on top face ---
        result = (
            result.faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(wall_outer_w, wall_outer_l)
            .rect(inner_w, inner_l)      # inner wire
            .extrude(wall_height)
        )
    
        # --- Fillet inside vertical edges near the inner rectangle corners ---
        # Use NearestToPointSelector repeatedly to pick the 4 inner-corner vertical edges.
        corner_pts = [
            ( inner_w/2,  inner_l/2, 0),
            ( inner_w/2, -inner_l/2, 0),
            (-inner_w/2,  inner_l/2, 0),
            (-inner_w/2, -inner_l/2, 0),
        ]
    
        for pt in corner_pts:
            result = (
                result.edges("|Z")
                .edges(selectors.NearestToPointSelector(pt))
                .fillet(inside_fillet_r)
            )
    
        # --- Translate as requested (based on final bounding box size) ---
        bb = result.val().BoundingBox()
        length = bb.xlen
        width = bb.ylen
        height = bb.zlen
    
        tx = (length / 2.0) - 0.030417
        ty = (width  / 2.0) - 0.030417 + 0.001564
        tz = (height / 2.0)
    
        result = result.translate((tx, ty, tz))
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00998749/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00998749/gpt_generated.step')
