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
        # Trapezoid dimensions
        base_length = 0.495408
        top_length = 0.148743
        trap_height = 0.233091
        extrude_width = 0.744939
    
        # Centered trapezoid vertices
        # Bottom edge centered at x=0, y=0
        # Top edge centered at x=0, y=trap_height
        half_base = base_length / 2
        half_top = top_length / 2
    
        # Define the 4 vertices of the trapezoid (in XY plane)
        # Going counterclockwise:
        # Bottom-left, Bottom-right, Top-right, Top-left
        pts = [
            (-half_base, 0),
            ( half_base, 0),
            ( half_top,  trap_height),
            (-half_top,  trap_height),
        ]
    
        # Create the trapezoid profile and extrude
        result = (
            cq.Workplane("XY")
            .moveTo(pts[0][0], pts[0][1])
            .lineTo(pts[1][0], pts[1][1])
            .lineTo(pts[2][0], pts[2][1])
            .lineTo(pts[3][0], pts[3][1])
            .close()
            .extrude(extrude_width)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00985494/gpt_generated.stl')
