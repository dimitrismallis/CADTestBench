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
        # --- Parameters ---
        cyl_d = 40.0
        cyl_r = cyl_d / 2.0
        cyl_h = 60.0
    
        # Portion to remove: ~1/4 of height and ~1/4-ish of diameter scale
        cut_depth = cyl_h * 0.25            # remove top quarter of height
        cut_w = cyl_d * 0.50                # footprint about half the diameter in X
        cut_l = cyl_d * 0.50                # footprint about half the diameter in Y
    
        # --- Base cylinder ---
        base = cq.Workplane("XY").circle(cyl_r).extrude(cyl_h)
    
        # --- Cut from the top ---
        # Create a cutting box located at the top face and extending downward
        cutter = (
            cq.Workplane("XY")
            .box(cut_w, cut_l, cut_depth, centered=(True, True, False))
            .translate((cyl_r - cut_w / 2.0, cyl_r - cut_l / 2.0, cyl_h - cut_depth))
        )
    
        result = base.cut(cutter)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00001615/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00001615/gpt_generated.step')
