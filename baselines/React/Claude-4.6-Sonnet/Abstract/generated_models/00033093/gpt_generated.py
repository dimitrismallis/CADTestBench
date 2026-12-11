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
        plate_length = 100.0   # X dimension
        plate_width  = 60.0    # Y dimension
        plate_height = 5.0     # Z (thickness)
    
        hole_diameter = 8.0    # diameter of each hole
        hole_offset   = 15.0   # offset from centerline (Y direction)
        hole_x_pos    = 0.0    # centered along X axis
    
        # Create the rectangular plate
        plate = (
            cq.Workplane("XY")
            .rect(plate_length, plate_width)
            .extrude(plate_height)
        )
    
        # Cut two symmetric holes offset from the centerline
        # Both holes are at the same X position (center), offset ±hole_offset in Y
        result = (
            plate
            .faces(">Z")
            .workplane()
            .pushPoints([
                (hole_x_pos,  hole_offset),   # above centerline
                (hole_x_pos, -hole_offset),   # below centerline
            ])
            .hole(hole_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00033093/gpt_generated.stl')
