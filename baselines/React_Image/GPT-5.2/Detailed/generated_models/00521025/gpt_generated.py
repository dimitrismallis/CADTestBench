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
        L = 1.0      # X
        W = 0.1      # Y
        H = 1.25     # Z
    
        hole_L = 0.5
        hole_W = 0.1
        hole_H = 0.075
        bottom_pad = 0.25
    
        extra_extrude = 0.02
    
        total_H = H + extra_extrude
    
        # Main prism centered at origin
        part = cq.Workplane("XY").box(L, W, total_H, centered=True)
    
        # Hole as a cutting solid, centered in X/Y and located near the bottom in Z
        # Base of main prism is at z = -total_H/2
        hole_bottom_z = -total_H / 2.0 + bottom_pad
        hole_center_z = hole_bottom_z + hole_H / 2.0
    
        cutter = (
            cq.Workplane("XY")
            .box(hole_L, hole_W, hole_H, centered=True)
            .translate((0.0, 0.0, hole_center_z))
        )
    
        part = part.cut(cutter)
    
        # Slight translate for visualization
        part = part.translate((0.2, 0.0, 0.1))
    
        return part
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00521025/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00521025/gpt_generated.step')
