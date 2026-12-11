import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        R_large = 0.485133 / 2   # 0.242567
        R_small = 0.157385 / 2   # 0.078693
        total_length = 0.993343
        extrude_width = 0.243343
    
        # Center-to-center distance
        d = total_length - R_large - R_small  # 0.672083
    
        # Large circle center at (0,0), small circle center at (d, 0)
        cx_L = 0.0
        cy_L = 0.0
        cx_S = d
        cy_S = 0.0
    
        # External tangent angle
        sin_a = (R_large - R_small) / d
        cos_a = math.sqrt(1.0 - sin_a**2)
        alpha = math.asin(sin_a)
    
        # Tangent points:
        # Top tangent: normal pointing in direction (sin_a, cos_a) rotated...
        # For external tangent above x-axis:
        # Angle from center to tangent point on large circle = pi/2 + alpha
        # Angle from center to tangent point on small circle = pi/2 + alpha (same for external)
    
        angle_top = math.pi / 2 + alpha
        angle_bot = -(math.pi / 2 + alpha)
    
        # Tangent points on large circle
        tL_top = (cx_L + R_large * math.cos(angle_top), cy_L + R_large * math.sin(angle_top))
        tL_bot = (cx_L + R_large * math.cos(angle_bot), cy_L + R_large * math.sin(angle_bot))
    
        # Tangent points on small circle
        tS_top = (cx_S + R_small * math.cos(angle_top), cy_S + R_small * math.sin(angle_top))
        tS_bot = (cx_S + R_small * math.cos(angle_bot), cy_S + R_small * math.sin(angle_bot))
    
        # Verify tangent line is correct: the line from tL_top to tS_top should be tangent to both circles
        # Check: distance from cx_L,cy_L to the line tL_top->tS_top should equal R_large
        # (It should be by construction)
    
        # Build the closed profile wire:
        # Start at tL_top, go along top tangent line to tS_top,
        # then arc around small circle (top to bottom, going clockwise = right side),
        # then along bottom tangent line from tS_bot back to tL_bot,
        # then arc around large circle (bottom to top, going clockwise = left side)
    
        # Arc midpoints for the arcs:
        # Small circle arc: from tS_top to tS_bot going around the right side (positive x side)
        # Midpoint of arc at angle 0 (rightmost point of small circle)
        mid_S = (cx_S + R_small, cy_S)  # rightmost point
    
        # Large circle arc: from tL_bot to tL_top going around the left side (negative x side)
        # Midpoint of arc at angle pi (leftmost point of large circle)
        mid_L = (cx_L - R_large, cy_L)  # leftmost point
    
        # Build wire using CadQuery
        profile = (
            cq.Workplane("XY")
            .moveTo(tL_top[0], tL_top[1])
            .lineTo(tS_top[0], tS_top[1])
            .threePointArc(mid_S, tS_bot)
            .lineTo(tL_bot[0], tL_bot[1])
            .threePointArc(mid_L, tL_top)
            .close()
        )
    
        result = profile.extrude(extrude_width)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00037276/gpt_generated.stl')
