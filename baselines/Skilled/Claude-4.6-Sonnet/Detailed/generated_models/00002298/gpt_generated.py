
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Main rectangular prism dimensions
    length = 0.75
    width = 0.28043
    height = 0.02045

    # Cut-out dimensions
    cut_length = 0.318403
    cut_width = 0.157741

    # Cut-out offset above midpoint of width
    cut_offset_y = 0.021963

    # Create the main rectangular prism centered at origin
    main_prism = cq.Workplane("XY").box(length, width, height, centered=True)

    # The cut-out is centered along the length (x=0)
    # and offset above the midpoint of width by cut_offset_y
    # We cut through the full height (cutThruAll)
    main_prism = (
        main_prism
        .faces(">Z")
        .workplane()
        .center(0, cut_offset_y)
        .rect(cut_length, cut_width)
        .cutThruAll()
    )

    # Rotate the entire part by -90 degrees around the X-axis
    # and center/align properly in 3D space
    result = (
        main_prism
        .rotate((0, 0, 0), (1, 0, 0), -90)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00002298/gpt_generated.stl")