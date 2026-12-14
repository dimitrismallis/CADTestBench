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
        # Overall envelope of the "U" profile in XY
        outer_w = 80.0   # total width (X)
        outer_h = 50.0   # total height (Y)
    
        # Thickness of the top horizontal section (the "bridge" of the U)
        top_thk = 12.0
    
        # Leg (upright column) widths - slightly larger than the top thickness
        leg_w = 16.0     # wider than top_thk to satisfy prompt
    
        # 3D extrusion depth (table "length")
        depth = 30.0
    
        # --- Derived sizes ---
        # Inner void rectangle size (what gets cut out)
        inner_w = outer_w - 2.0 * leg_w
        inner_h = outer_h - top_thk
        if inner_w <= 0 or inner_h <= 0:
            raise ValueError("Invalid parameters: inner cutout must be positive in both dimensions.")
    
        # --- Build 2D U-profile and extrude ---
        # Start with outer rectangle, subtract inner rectangle shifted downward so the top bar remains
        u_profile = (
            cq.Workplane("XY")
            .rect(outer_w, outer_h)
            .rect(inner_w, inner_h)          # will be used for a cut
            .extrude(depth)
        )
    
        # Cut the inner void: select the top face and cut a rectangular pocket down through the solid
        # Place the cutout centered in X, and shifted toward -Y so that top_thk remains.
        cut = (
            cq.Workplane("XY")
            .center(0, -(outer_h/2 - top_thk - inner_h/2))
            .rect(inner_w, inner_h)
            .extrude(depth + 1.0)  # ensure full cut
        )
    
        result = u_profile.cut(cut)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00985066/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00985066/gpt_generated.step')
