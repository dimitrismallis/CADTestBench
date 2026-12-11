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
        rect_length = 80.0
        rect_width = 50.0
        rect_height = 5.0
        cutout_size = 10.0  # size of the square cutouts at corners
    
        # Create the base rectangle (extruded)
        base = cq.Workplane("XY").rect(rect_length, rect_width).extrude(rect_height)
    
        # Define corner positions for the cutouts
        # Corners are at (±(rect_length/2 - cutout_size/2), ±(rect_width/2 - cutout_size/2))
        half_l = rect_length / 2
        half_w = rect_width / 2
        offset = cutout_size / 2
    
        corner_positions = [
            (-half_l + offset, -half_w + offset),  # bottom-left
            ( half_l - offset, -half_w + offset),  # bottom-right
            (-half_l + offset,  half_w - offset),  # top-left
            ( half_l - offset,  half_w - offset),  # top-right
        ]
    
        # Cut square cutouts at each corner
        result = (
            base
            .faces(">Z").workplane()
            .pushPoints(corner_positions)
            .rect(cutout_size, cutout_size)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00670274/gpt_generated.stl')
