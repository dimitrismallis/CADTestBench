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
        length = 1.5
        width = 0.40625
        height = 0.023438
        hole_diameter = 0.046875
        hole_radius = hole_diameter / 2
    
        # Padding values
        side_padding = 0.048699
        width_padding = 0.039062
        left_padding = 0.242188
        right_padding = 0.242228
    
        # Create the base rectangle and extrude
        part = cq.Workplane("XY").rect(length, width).extrude(height)
    
        # Calculate hole positions
        # Hole 1: centered along width near one end (using left_padding for X position)
        hole1_x = -length/2 + left_padding
        hole1_y = 0  # centered along width
    
        # Holes 2 and 3: near opposite end in triangular formation
        # Using right_padding for X position, and width_padding for Y positions
        hole2_x = length/2 - right_padding
        hole2_y = width/2 - width_padding  # upper hole
    
        hole3_x = length/2 - right_padding
        hole3_y = -width/2 + width_padding  # lower hole
    
        # Define all hole locations
        hole_locations = [
            (hole1_x, hole1_y),
            (hole2_x, hole2_y),
            (hole3_x, hole3_y)
        ]
    
        # Create the holes using pushPoints for accurate positioning
        part = (part
                .faces(">Z")  # Select top face
                .workplane()  # Create workplane on top face
                .pushPoints(hole_locations)  # Push all hole locations
                .hole(hole_diameter)  # Create holes at all locations
               )
    
        # Translate the part so that the base aligns with the origin in Z-axis
        # Moving it up by half the height
        part = part.translate((0, 0, height/2))
    
        return part
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00996473/gpt_generated.stl')
