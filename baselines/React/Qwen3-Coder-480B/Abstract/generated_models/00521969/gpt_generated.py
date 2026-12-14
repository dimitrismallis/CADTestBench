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
        square_size = 20.0  # Size of the square
        corner_radius = 3.0  # Radius for rounding corners
        extrude_height = 10.0  # Height of extrusion
    
        # Create a rectangle, extrude it, then fillet the vertical edges
        result = (
            cq.Workplane("XY")
            .rect(square_size, square_size)
            .extrude(extrude_height)
            .edges("|Z")  # Select vertical edges (parallel to Z axis)
            .fillet(corner_radius)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00521969/gpt_generated.stl')
