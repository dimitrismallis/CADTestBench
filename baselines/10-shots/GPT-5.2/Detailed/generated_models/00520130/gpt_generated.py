
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Main block dimensions
    main_len = 1.05   # X
    main_wid = 0.375  # Y
    height = 0.9      # Z

    # Side protrusion (groove feature) dimensions
    side_len = 0.6    # X
    side_wid = 0.15   # Y (thickness protruding out from the side face)

    # Base solid (centered on origin)
    base = cq.Workplane("XY").box(main_len, main_wid, height, centered=True)

    # Left and right faces of the base
    left_face = base.faces("<X").workplane(centerOption="CenterOfBoundBox")
    right_face = base.faces(">X").workplane(centerOption="CenterOfBoundBox")

    # On each side face, sketch a centered rectangle and extrude outward from the base
    # Using .extrude(..., combine=True) on a face workplane extrudes along the face normal.
    result = (
        left_face
        .rect(side_len, side_wid)
        .extrude(height, combine=True)
        .workplane()  # reset to avoid chaining issues

        .add(
            right_face
            .rect(side_len, side_wid)
            .extrude(height, combine=True)
        )
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00520130/gpt_generated.stl")