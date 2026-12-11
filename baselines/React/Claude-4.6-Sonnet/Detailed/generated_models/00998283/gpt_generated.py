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
        # Isosceles trapezium dimensions
        base = 0.3       # bottom length
        top = 0.225      # top length
        height = 0.1875  # height of trapezium
        extrude_len = 0.75  # extrusion length
    
        # Half-widths
        half_base = base / 2      # 0.15
        half_top = top / 2        # 0.1125
        half_height = height / 2  # 0.09375
    
        # Define the 4 vertices of the isosceles trapezium centered at origin
        # Bottom-left, Bottom-right, Top-right, Top-left
        pts = [
            (-half_base, -half_height),  # bottom-left
            ( half_base, -half_height),  # bottom-right
            ( half_top,   half_height),  # top-right
            (-half_top,   half_height),  # top-left
        ]
    
        # Create the trapezoid profile on XY plane and extrude along Z
        result = (
            cq.Workplane("XY")
            .moveTo(pts[0][0], pts[0][1])
            .lineTo(pts[1][0], pts[1][1])
            .lineTo(pts[2][0], pts[2][1])
            .lineTo(pts[3][0], pts[3][1])
            .close()
            .extrude(extrude_len)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00998283/gpt_generated.stl')
