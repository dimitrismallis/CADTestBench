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
        # --- Parameters (units as specified) ---
        base_len = 0.345
        base_wid = 0.0024
        base_thk = 0.0024  # small marginal thickness
    
        rod_x = 0.00375
        rod_y = 0.75
        rod_h = 3.0 * base_len  # 1.035
    
        # --- Base plate ---
        base = cq.Workplane("XY").box(base_len, base_wid, base_thk, centered=True)
    
        # --- Rod: vertical (+Z), at one corner, but nudged outward so it is visible in render ---
        x_corner = base_len / 2.0
        y_corner = base_wid / 2.0
        z_top = base_thk / 2.0
    
        # Keep contact at the corner along +X edge; nudge outward in +Y by a tiny epsilon
        eps = 0.001  # small visual separation (still effectively at the corner)
        rod_center = (
            x_corner - rod_x / 2.0,
            y_corner + eps + rod_y / 2.0,   # outside the base in +Y
            z_top + rod_h / 2.0
        )
    
        rod = cq.Workplane("XY").box(rod_x, rod_y, rod_h, centered=True).translate(rod_center)
    
        return base.union(rod)
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00019066/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00019066/gpt_generated.step')
