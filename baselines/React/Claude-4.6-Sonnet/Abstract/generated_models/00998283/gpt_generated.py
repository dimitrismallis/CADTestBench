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
        # Isosceles trapezoid parameters
        bottom_width = 60.0   # wider base
        top_width = 30.0      # narrower top
        height = 40.0         # height of the trapezoid cross-section
        extrude_length = 200.0  # large extrusion length
    
        # Calculate the x-offsets for the trapezoid vertices
        # Centered on origin
        half_bottom = bottom_width / 2.0
        half_top = top_width / 2.0
    
        # Vertices of the isosceles trapezoid (in XY plane):
        # Bottom-left, Bottom-right, Top-right, Top-left
        pts = [
            (-half_bottom, 0),
            ( half_bottom, 0),
            ( half_top,    height),
            (-half_top,    height),
        ]
    
        # Build the trapezoid profile using the Fluent API
        result = (
            cq.Workplane("XY")
            .moveTo(pts[0][0], pts[0][1])
            .lineTo(pts[1][0], pts[1][1])
            .lineTo(pts[2][0], pts[2][1])
            .lineTo(pts[3][0], pts[3][1])
            .close()
            .extrude(extrude_length)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00998283/gpt_generated.stl')
