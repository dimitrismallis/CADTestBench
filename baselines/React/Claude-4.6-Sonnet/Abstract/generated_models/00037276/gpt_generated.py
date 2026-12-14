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
        # Parameters
        R = 20.0   # large circle radius
        r = 10.0   # small circle radius
        d = 40.0   # distance between centers (≈ diameter of large circle)
    
        # Compute tangent angle
        sin_a = (R - r) / d   # = 0.25
        cos_a = math.sqrt(1 - sin_a**2)
    
        # Tangent points
        # Upper tangent: T1 on large circle, T2 on small circle
        T1  = ( R * sin_a,  R * cos_a)   # upper left
        T2  = (d + r * sin_a,  r * cos_a)   # upper right
        # Lower tangent
        T1p = ( R * sin_a, -R * cos_a)   # lower left
        T2p = (d + r * sin_a, -r * cos_a)   # lower right
    
        # Arc midpoints
        # Right arc midpoint (on small circle, rightmost point)
        arc_right_mid = (d + r, 0.0)
        # Left arc midpoint (on large circle, leftmost point)
        arc_left_mid  = (-R, 0.0)
    
        # Build the closed wire profile using CadQuery
        # The profile goes:
        # T1 -> (line) -> T2 -> (arc right) -> T2p -> (line) -> T1p -> (arc left) -> T1
    
        result = (
            cq.Workplane("XY")
            .moveTo(T1[0], T1[1])
            .lineTo(T2[0], T2[1])
            .threePointArc(arc_right_mid, T2p)
            .lineTo(T1p[0], T1p[1])
            .threePointArc(arc_left_mid, T1)
            .close()
            .extrude(5)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00037276/gpt_generated.stl')
