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
        cyl_d = 30.0          # wide
        cyl_h = 12.0          # short
    
        block_len = 42.0      # longer than cylinder diameter
        block_w = 8.0         # narrow
        block_h = 4.0         # very short
    
        # place block so it protrudes outward from curved surface,
        # and is centered in Y and near the top in Z.
        # Cylinder spans z = [-cyl_h/2, +cyl_h/2] because centered=True.
        z_block_center = (cyl_h / 2.0) - (block_h / 2.0)  # "from the top, center"
        x_block_center = (cyl_d / 2.0) + (block_w / 2.0)  # tangent to cylinder side
    
        # --- Base cylinder ---
        base = cq.Workplane("XY").cylinder(cyl_h, cyl_d / 2.0)
    
        # --- Rectangular "mouthpiece" block ---
        # Oriented: length along Y, width along X, height along Z.
        block = (
            cq.Workplane("XY")
            .box(block_w, block_len, block_h, centered=True)
            .translate((x_block_center, 0, z_block_center))
        )
    
        result = base.union(block)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00689273/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00689273/gpt_generated.step')
