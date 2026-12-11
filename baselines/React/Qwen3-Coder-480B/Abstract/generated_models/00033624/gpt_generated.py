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
        length = 100
        width = 20
        height = 10
        hole_diameter = 5
        hole_from_end = 10
        hole_from_side = 5
    
        # Create the base rectangle and extrude it
        result = cq.Workplane("XY").box(length, width, height)
    
        # Select the top face and create a workplane
        result = result.faces(">Z").workplane()
    
        # Define hole positions: two holes near one end
        # Coordinates relative to the center of the box
        hole_x = -length/2 + hole_from_end  # Near one end
        hole_positions = [
            (hole_x, hole_from_side),
            (hole_x, -hole_from_side)
        ]
    
        # Create holes at specified positions
        result = result.pushPoints(hole_positions).hole(hole_diameter)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00033624/gpt_generated.stl')
