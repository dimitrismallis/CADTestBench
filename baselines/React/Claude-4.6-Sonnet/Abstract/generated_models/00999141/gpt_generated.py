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
        bottom_length = 80.0      # bottom base length
        base_angle_deg = 70.0     # base angle in degrees
        height = 40.0             # height of trapezoid
        extrude_depth = 5.0       # extrusion thickness
    
        # Calculate top base length
        # offset = height / tan(base_angle)
        base_angle_rad = math.radians(base_angle_deg)
        offset = height / math.tan(base_angle_rad)
        top_length = bottom_length - 2 * offset
    
        # Define trapezoid vertices (centered at origin)
        # Bottom base centered at y = -height/2
        # Top base centered at y = +height/2
        half_bottom = bottom_length / 2.0
        half_top = top_length / 2.0
        y_bottom = -height / 2.0
        y_top = height / 2.0
    
        # Vertices (counter-clockwise):
        # Bottom-left, Bottom-right, Top-right, Top-left
        p1 = (-half_bottom, y_bottom)
        p2 = ( half_bottom, y_bottom)
        p3 = ( half_top,    y_top)
        p4 = (-half_top,    y_top)
    
        # Build the trapezoid using the Fluent API
        result = (
            cq.Workplane("XY")
            .moveTo(p1[0], p1[1])
            .lineTo(p2[0], p2[1])
            .lineTo(p3[0], p3[1])
            .lineTo(p4[0], p4[1])
            .close()
            .extrude(extrude_depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00999141/gpt_generated.stl')
