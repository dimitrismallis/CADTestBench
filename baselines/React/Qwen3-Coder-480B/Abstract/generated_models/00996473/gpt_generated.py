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
        # Create a long rectangular base
        length = 100.0
        width = 30.0
        height = 5.0
    
        # Create the base rectangle and extrude it
        result = cq.Workplane("XY").rect(length, width).extrude(height)
    
        # Define positions for three holes in a triangular formation
        hole_diameter = 5.0
        hole_spacing = 20.0
    
        # Create a workplane on the top face for placing holes
        # Place three holes in a triangular pattern
        hole_positions = [
            (0, hole_spacing/2),  # Top of triangle
            (-hole_spacing/2, -hole_spacing/2),  # Bottom left of triangle
            (hole_spacing/2, -hole_spacing/2)   # Bottom right of triangle
        ]
    
        # Push points and create holes
        result = result.faces(">Z").workplane().pushPoints(hole_positions).hole(hole_diameter)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00996473/gpt_generated.stl')
