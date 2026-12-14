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
        # Define parameters
        square_size = 100
        extrude_height = 5
        triangle_leg_length = 40
    
        # Create the base square and extrude it
        base = cq.Workplane("XY").box(square_size, square_size, extrude_height)
    
        # Create a triangular cutout in the bottom-right corner
        # Define the three points of the right triangle
        # Right angle at (50, -50) which is the bottom-right corner
        # Other two points at (10, -50) and (50, -10)
        triangle_points = [
            (square_size/2, -square_size/2),  # Bottom-right corner (50, -50)
            (square_size/2 - triangle_leg_length, -square_size/2),  # Left along bottom edge (10, -50)
            (square_size/2, -square_size/2 + triangle_leg_length)   # Up along right edge (50, -10)
        ]
    
        triangle_cut = (
            cq.Workplane("XY")
            .polyline(triangle_points)
            .close()
            .extrude(extrude_height)
        )
    
        # Cut the triangle from the base
        result = base.cut(triangle_cut)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00673788/gpt_generated.stl')
