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
        thickness = 3.0               # small extrusion for a plate
        bottom_base = 80.0            # longer base length
        base_angle_deg = 70.0         # base angle (with the bottom base)
        height = 30.0                 # trapezoid height
    
        # Derived top base from base angle and height:
        # horizontal inset on each side = height / tan(angle)
        inset = height / math.tan(math.radians(base_angle_deg))
        top_base = bottom_base - 2.0 * inset
        if top_base <= 1e-3:
            # keep it valid if parameters are changed later
            top_base = 5.0
            inset = (bottom_base - top_base) / 2.0
    
        # Coordinates for an isosceles trapezoid centered at origin
        # Bottom edge at y = -height/2, top edge at y = +height/2
        yb = -height / 2.0
        yt = +height / 2.0
    
        x_bl = -bottom_base / 2.0
        x_br = +bottom_base / 2.0
        x_tl = x_bl + inset
        x_tr = x_br - inset
    
        # --- Build ---
        wp = (
            cq.Workplane("XY")
            .moveTo(x_bl, yb)
            .lineTo(x_br, yb)
            .lineTo(x_tr, yt)
            .lineTo(x_tl, yt)
            .close()
            .extrude(thickness)
        )
    
        return wp
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00999141/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00999141/gpt_generated.step')
