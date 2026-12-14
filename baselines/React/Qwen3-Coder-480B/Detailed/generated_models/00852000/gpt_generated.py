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
        base_length = 0.830095
        base_height = 0.1703531
        inner_length = 0.676879
        inner_depth = 0.105467
        center_circle_diameter = 0.327945
        center_circle_height = 0.105467
        corner_circle_diameter = 0.25606
        corner_circle_height = 0.094448
    
        # Create the base square
        result = cq.Workplane("XY").box(base_length, base_length, base_height, centered=(True, True, False))
    
        # Hollow out the inside with a smaller square (cut pocket from top)
        result = result.faces(">Z").workplane().rect(inner_length, inner_length).cutBlind(-inner_depth)
    
        # Create a small circle at the bottom center, extruded upward
        result = result.faces("<Z").workplane().circle(center_circle_diameter/2).extrude(center_circle_height)
    
        # Create four smaller circles positioned at the corners on top of the square
        # Position them at the corners, accounting for their radius so they stay on the surface
        offset = base_length/2 - corner_circle_diameter/2 - 0.001  # Small tolerance to ensure they're on the surface
        corner_positions = [
            (offset, offset),
            (-offset, offset),
            (offset, -offset),
            (-offset, -offset)
        ]
    
        # Add the corner circles on top of the main square
        result = result.faces(">Z").workplane().pushPoints(corner_positions).circle(corner_circle_diameter/2).extrude(corner_circle_height)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00852000/gpt_generated.stl')
