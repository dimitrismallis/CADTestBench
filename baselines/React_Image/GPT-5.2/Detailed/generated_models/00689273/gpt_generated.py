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
        cyl_h = 0.325804
        cyl_d = 0.651607
        cyl_r = cyl_d / 2.0
    
        blk_w = 0.201998   # narrow width (X)
        blk_h = 0.065161   # short height (Z)
        blk_l = 0.839006   # long length (Y)
    
        # Placement tuning
        # Make the block sit on the top face but slightly raised
        z_raise = 0.01
        # Push it outward so it emerges from one "sector" of the cylinder's curved surface
        # Keep a small overlap into the cylinder to ensure a robust union
        overlap_into_cyl = 0.02
        y_shift = (cyl_r - overlap_into_cyl) + blk_l / 2.0
    
        # --- Base cylinder (axis along Z) ---
        base = cq.Workplane("XY").cylinder(cyl_h, cyl_r)
    
        # --- Rectangular block (tab) ---
        # Oriented with:
        #  - X: width (blk_w)
        #  - Y: length (blk_l)
        #  - Z: height (blk_h)
        tab = (
            cq.Workplane("XY")
            .box(blk_w, blk_l, blk_h, centered=True)
            # place it above the cylinder top face, slightly raised
            .translate((0, y_shift, cyl_h / 2.0 + blk_h / 2.0 + z_raise))
        )
    
        # --- Combine ---
        result = base.union(tab)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00689273/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00689273/gpt_generated.step')
