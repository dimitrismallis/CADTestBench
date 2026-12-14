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
        bottom_length = 0.495408
        top_length = 0.148743
        trapezoid_height = 0.233091
        prism_width = 0.744939
    
        # Calculate the x offset for the top and bottom to center the trapezoid
        half_height = trapezoid_height / 2
        half_bottom = bottom_length / 2
        half_top = top_length / 2
    
        # Vertices of the trapezoid (centered at origin)
        # Start from bottom left, go counterclockwise
        pts = [
            (-half_bottom, -half_height),  # Bottom left
            (half_bottom, -half_height),   # Bottom right
            (half_top, half_height),       # Top right
            (-half_top, half_height),      # Top left
        ]
    
        # Create the 2D trapezoid profile
        trapezoid = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(prism_width)
            .translate((0, 0, -prism_width/2))  # Center the prism along Z
        )
    
        return trapezoid
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00985494/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00985494/gpt_generated.step')
