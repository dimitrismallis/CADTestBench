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
        # Dimensions
        rect_length = 0.525   # X direction
        rect_width  = 0.75    # Y direction (extrusion depth)
        rect_height = 0.1125  # Z direction
    
        trap_long_base  = 0.525  # = rect_length
        trap_short_base = 0.3
        trap_height     = 0.1125  # = rect_height
    
        rl = rect_length / 2      # 0.2625 - half rect length
        rh = rect_height          # 0.1125
        tl = trap_long_base / 2   # 0.2625 - half trap long base
        ts = trap_short_base / 2  # 0.15   - half trap short base
        th = trap_height           # 0.1125
    
        # Combined profile points in XZ plane (x, z):
        # Rectangle bottom-left -> bottom-right -> top-right
        # then trapezoid: short base right -> long base right -> long base left -> short base left
        # then rectangle top-left -> back to start
        pts = [
            (-rl, 0),           # 0: bottom-left of rectangle
            ( rl, 0),           # 1: bottom-right of rectangle
            ( rl, rh),          # 2: top-right of rectangle
            ( ts, rh),          # 3: right end of trapezoid short base
            ( tl, rh + th),     # 4: top-right of trapezoid (long base)
            (-tl, rh + th),     # 5: top-left of trapezoid (long base)
            (-ts, rh),          # 6: left end of trapezoid short base
            (-rl, rh),          # 7: top-left of rectangle
        ]
    
        # Draw profile on XZ plane, extrude symmetrically in Y direction
        result = (
            cq.Workplane("XZ")
            .moveTo(pts[0][0], pts[0][1])
            .lineTo(pts[1][0], pts[1][1])
            .lineTo(pts[2][0], pts[2][1])
            .lineTo(pts[3][0], pts[3][1])
            .lineTo(pts[4][0], pts[4][1])
            .lineTo(pts[5][0], pts[5][1])
            .lineTo(pts[6][0], pts[6][1])
            .lineTo(pts[7][0], pts[7][1])
            .close()
            .extrude(rect_width / 2, both=True)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00681760/gpt_generated.stl')
