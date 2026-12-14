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
        length = 150.0   # along X
        width = 80.0     # along Y
        thickness = 5.0  # along Z
    
        hole_radius = 5.0       # small compared to rectangle
        hole_diameter = hole_radius * 2
    
        # Near top-left corner: top = +Y side, left = -X side
        # Place holes near top-left, spaced along the length (X direction)
        # Top-left corner in centered coords: (-length/2, +width/2)
        # Offset inward so holes are fully inside the plate
        margin_x = 15.0   # distance from left edge to first hole center
        margin_y = 15.0   # distance from top edge to hole centers
        spacing = 20.0    # spacing between hole centers along X
    
        # Hole centers (in workplane XY coords, plate centered at origin)
        hole_y = width / 2 - margin_y   # near top
        hole_x_start = -length / 2 + margin_x  # near left
    
        hole_positions = [
            (hole_x_start + i * spacing, hole_y)
            for i in range(3)
        ]
    
        # Create the rectangular plate
        result = (
            cq.Workplane("XY")
            .rect(length, width)
            .extrude(thickness)
            .faces(">Z")
            .workplane()
            .pushPoints(hole_positions)
            .circle(hole_radius)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00984033/gpt_generated.stl')
