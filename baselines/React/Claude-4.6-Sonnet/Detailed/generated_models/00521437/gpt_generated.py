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
        # Base plate dimensions
        plate_length = 0.03547   # X direction
        plate_width  = 1.27689   # Y direction
        plate_height = 0.14188   # Z direction
    
        # Hole dimensions
        hole_length = 0.03547    # X direction (same as plate)
        hole_width  = 0.5677508  # Y direction
        hole_depth  = 0.094585   # Z direction (extruded negatively)
    
        # Padding
        padding = 0.047292
    
        # Calculate hole center positions in Y
        # Left hole center: from left edge + padding + half hole width
        left_hole_center_y  = -plate_width/2 + padding + hole_width/2
        right_hole_center_y =  plate_width/2 - padding - hole_width/2
    
        # Create base plate centered at origin
        result = (
            cq.Workplane("XY")
            .box(plate_length, plate_width, plate_height)
        )
    
        # Cut left hole
        result = (
            result
            .faces(">Z").workplane()
            .center(0, left_hole_center_y)
            .rect(hole_length, hole_width)
            .cutBlind(hole_depth)
        )
    
        # Cut right hole
        result = (
            result
            .faces(">Z").workplane()
            .center(0, right_hole_center_y)
            .rect(hole_length, hole_width)
            .cutBlind(hole_depth)
        )
    
        # Translate: offset 0.111555 in y-direction, centered in z
        # The box is already centered at origin (z centered), so we just translate in y
        result = result.translate((0, 0.111555, 0))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00521437/gpt_generated.stl')
