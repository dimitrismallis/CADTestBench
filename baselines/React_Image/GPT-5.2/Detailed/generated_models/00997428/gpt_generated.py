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
        # --- Parameters (units as given) ---
        outer_d = 0.503822
        outer_r = outer_d / 2.0
        height = 0.75
    
        inner_d = 0.426316
        inner_r = inner_d / 2.0
        inner_cut_depth = 0.710526  # blind cut depth from the top, leaving a bottom
    
        rod_d = 0.05921
        rod_r = rod_d / 2.0
        rod_len = 0.631579
    
        top_margin = 0.049342
        rod_z = height - top_margin  # Z position of rod centerline
    
        # --- Outer cylinder (bucket body) ---
        bucket = cq.Workplane("XY").circle(outer_r).extrude(height)
    
        # --- Inner cavity (cut from top, not through) ---
        bucket = (
            bucket
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(inner_r)
            .cutBlind(-inner_cut_depth)  # negative goes downward into the solid from the top face
        )
    
        # --- Horizontal rod (cylinder along X) ---
        # On YZ plane, extrude along +X by rod_len, then shift by -rod_len/2 to center it on X=0.
        rod = (
            cq.Workplane("YZ")
            .circle(rod_r)
            .extrude(rod_len)
            .translate((-rod_len / 2.0, 0, rod_z))
        )
    
        result = bucket.union(rod)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00997428/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00997428/gpt_generated.step')
