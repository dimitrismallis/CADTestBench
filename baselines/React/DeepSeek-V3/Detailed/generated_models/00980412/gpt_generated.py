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
        # Define dimensions
        base = 0.037173
        height = 0.759401
        thickness = 0.015931
        wall_thickness = 0.005  # Adjusted to be more visible
    
        # Create the outer triangle
        outer_triangle = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(base, 0)  # Base
            .lineTo(0, height)  # Hypotenuse
            .close()  # Close back to start
            .extrude(thickness)  # Create solid triangle
        )
    
        # Create inner hollow triangle
        inner_triangle = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(base, 0)
            .lineTo(0, height)
            .close()
            .offset2D(-wall_thickness)  # Offset inward
            .extrude(thickness)  # Extrude inner shape
        )
    
        # Cut inner from outer to create hollow triangle
        result = outer_triangle.cut(inner_triangle)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00980412/gpt_generated.stl')
