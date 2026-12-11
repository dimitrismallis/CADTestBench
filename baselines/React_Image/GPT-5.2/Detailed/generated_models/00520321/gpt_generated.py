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
        L = 1.23418
        W = 0.617188
        H = 0.75
    
        cyl_h = 0.140625
        cyl_d = 0.380469
        cyl_r = cyl_d / 2.0
    
        pad_from_length_edges = 0.118359  # padding from X-ends of prism to cylinder outer edge
    
        # Cylinder center offset in X:
        # (L/2 - x_center) - r = pad  => x_center = L/2 - pad - r
        x_off = (L / 2.0) - pad_from_length_edges - cyl_r
    
        # --- Main brick (centered) ---
        brick = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # Z position so cylinder top is flush with brick bottom face (at z = -H/2)
        cyl_center_z = (-H / 2.0) - (cyl_h / 2.0)
    
        # --- Cylinders (as separate solids, then union) ---
        cyls = (
            cq.Workplane("XY")
            .pushPoints([(-x_off, 0.0), (x_off, 0.0)])
            .cylinder(cyl_h, cyl_r, centered=True)
            .translate((0, 0, cyl_center_z))
        )
    
        return brick.union(cyls)
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00520321/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00520321/gpt_generated.step')
