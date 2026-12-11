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
        rect_len = 80.0   # larger side of rectangle (X direction)
        rect_wid = 40.0   # smaller side of rectangle (Y direction)
    
        trap_height = 30.0            # how far the trapezoid extends outward from rectangle (in -Y)
        trap_long_base = rect_len     # longer parallel side equals the rectangle's larger side
        trap_short_base = 50.0        # shorter parallel side; must be < rect_len for a trapezoid
    
        extrude_h = 120.0             # "large amount" extrusion height
    
        # Derived offsets for symmetric isosceles trapezoid
        dx = (trap_long_base - trap_short_base) / 2.0
    
        # Construct a single outline in the XY plane:
        # Rectangle is centered on X, spans Y from -rect_wid/2 .. +rect_wid/2
        xL = -rect_len / 2.0
        xR =  rect_len / 2.0
        yTop =  rect_wid / 2.0
        yBot = -rect_wid / 2.0
    
        # Trapezoid is attached to the rectangle along the rectangle's bottom long edge (y = yBot)
        # Its short base coincides with that edge, and it flares outward to a longer base at y = yBot - trap_height
        yTrap = yBot - trap_height
    
        # Short base endpoints (coincident with rectangle bottom edge)
        xS_L = -trap_short_base / 2.0
        xS_R =  trap_short_base / 2.0
    
        # Long base endpoints (same length as rectangle long side)
        xB_L = xL
        xB_R = xR
    
        profile = (
            cq.Workplane("XY")
            .moveTo(xL, yTop)
            .lineTo(xR, yTop)          # top edge of rectangle
            .lineTo(xR, yBot)          # right edge down to attachment edge
            .lineTo(xS_R, yBot)        # along bottom edge to right end of trapezoid short base
            .lineTo(xB_R, yTrap)       # right slanted side to trapezoid long base
            .lineTo(xB_L, yTrap)       # trapezoid long base
            .lineTo(xS_L, yBot)        # left slanted side back to short base
            .lineTo(xL, yBot)          # back to rectangle bottom-left corner
            .close()
        )
    
        result = profile.extrude(extrude_h)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00681760/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00681760/gpt_generated.step')
