import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Main rectangle dimensions
        main_width = 80.0   # X direction
        main_height = 40.0  # Y direction
        extrude_depth = 3.0  # Z direction (slight extrusion)
    
        # Hole dimensions: 1/8th the area of the main rectangle
        # Main area = 80 * 40 = 3200 mm²
        # Hole area = 3200 / 8 = 400 mm²
        # Make hole 20mm x 20mm = 400 mm² (horizontal orientation)
        hole_width = 20.0   # X direction (horizontal)
        hole_height = 20.0  # Y direction
    
        # Position hole near the bottom center
        # Main rectangle is centered at origin: Y ranges from -20 to +20
        # "Near bottom" means close to Y = -20
        # Center hole at Y = -20 + margin + hole_height/2
        margin = 5.0  # distance from bottom edge
        hole_center_x = 0.0
        hole_center_y = -main_height / 2 + margin + hole_height / 2
        # hole_center_y = -20 + 5 + 10 = -5
    
        result = (
            cq.Workplane("XY")
            # Create the main rectangle and extrude it
            .rect(main_width, main_height)
            .extrude(extrude_depth)
            # Select the top face to work on
            .faces(">Z")
            .workplane()
            # Move to hole center position
            .center(hole_center_x, hole_center_y)
            # Create the rectangular hole and cut through
            .rect(hole_width, hole_height)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00521025/gpt_generated.stl')
