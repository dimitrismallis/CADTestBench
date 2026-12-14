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
        block_l = 0.5
        block_w = 0.5
        block_h = 0.633333
    
        cyl_h = 0.116667
        cyl_d = 0.316667
        cyl_r = cyl_d / 2.0
    
        cav_l = 0.411666
        cav_w = 0.411666
        cav_depth = 0.533333
        bottom_recess = 0.05  # thickness of remaining floor at bottom
    
        # Consistency check: depth should equal (block_h - bottom_recess)
        # but we will honor the given numbers.
        # cav_depth_expected = block_h - bottom_recess
    
        # --- Base block: bottom aligned to Z=0 ---
        result = cq.Workplane("XY").box(block_l, block_w, block_h, centered=(True, True, False))
    
        # --- Top cylinder, centered on top face ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(cyl_r)
            .extrude(cyl_h)
        )
    
        # --- Bottom cavity (pocket) centered on bottom face, leaving 0.05 floor ---
        # Cut upward from the bottom face by cav_depth.
        result = (
            result
            .faces("<Z").workplane(centerOption="CenterOfMass")
            .rect(cav_l, cav_w)
            .cutBlind(cav_depth)
        )
    
        # --- Translate so base of rectangle aligns with ground plane (Z=0) ---
        # Since we built with centered=(..., False), base is already at Z=0,
        # but compute and correct robustly.
        bb = result.val().BoundingBox()
        result = result.translate((0, 0, -bb.zmin))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00520726/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00520726/gpt_generated.step')
