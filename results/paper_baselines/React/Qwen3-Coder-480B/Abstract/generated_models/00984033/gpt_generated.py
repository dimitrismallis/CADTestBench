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
        plate_length = 100  # mm
        plate_width = 50    # mm
        plate_height = 5    # mm
        hole_diameter = 5   # mm
        hole_spacing = 10   # mm between hole centers
    
        # Create the rectangular plate
        plate = cq.Workplane("XY").box(plate_length, plate_width, plate_height)
    
        # Select the top face and create a workplane
        top_face = plate.faces(">Z").workplane()
    
        # Calculate positions for holes near top-left corner
        # We'll place them with a margin from the edges
        margin_from_left = 15
        margin_from_top = 10
    
        # Starting point for the first hole (relative to center)
        start_x = -plate_length/2 + margin_from_left
        start_y = plate_width/2 - margin_from_top
    
        # Create three holes in a horizontal line
        holes = (
            top_face
            .center(start_x, start_y)  # Move to starting position
            .rarray(hole_spacing, 1, 3, 1)  # Create 3 holes in a row
            .hole(hole_diameter)
        )
    
        return holes
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00984033/gpt_generated.stl')
