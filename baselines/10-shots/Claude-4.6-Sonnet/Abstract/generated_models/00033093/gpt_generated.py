
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Plate dimensions
    plate_length = 100.0   # mm, along X
    plate_width  =  60.0   # mm, along Y
    plate_thick  =   8.0   # mm, along Z

    # Hole parameters
    hole_diameter = 8.0    # mm
    hole_offset_x = 25.0   # mm from centre along X (symmetric pair)
    hole_offset_y =  8.0   # mm offset from centreline along Y

    # Create the base plate
    result = (
        cq.Workplane("XY")
        .rect(plate_length, plate_width)
        .extrude(plate_thick)
        # Work on the top face to cut the holes
        .faces(">Z").workplane()
        # Left hole – offset in +Y from centreline
        .pushPoints([(-hole_offset_x,  hole_offset_y),
                     ( hole_offset_x,  hole_offset_y)])
        .hole(hole_diameter)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00033093/gpt_generated.stl")