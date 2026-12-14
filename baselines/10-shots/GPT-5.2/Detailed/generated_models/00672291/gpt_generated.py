
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (in given "units")
    length = 0.75          # overall extrusion length (along Z)
    main_width = 0.015     # thickness of the main vertical leg (in sketch X direction)
    main_height = 0.3      # height of the main vertical leg (in sketch Y direction)

    ext_width = 0.15       # width of the top extension (in sketch X direction)
    ext_height = main_width  # height of the top extension (in sketch Y direction)

    # Build an L-shaped 2D profile on the XY plane, then extrude along +Z for the length.
    # Sketch coordinates:
    # - Vertical leg: rectangle from (0, 0) to (main_width, main_height)
    # - Top extension: rectangle from (0, main_height - ext_height) to (ext_width, main_height)
    l_profile = (
        cq.Workplane("XY")
        .moveTo(0, 0)
        .lineTo(main_width, 0)
        .lineTo(main_width, main_height - ext_height)
        .lineTo(ext_width, main_height - ext_height)
        .lineTo(ext_width, main_height)
        .lineTo(0, main_height)
        .close()
    )

    final_result = l_profile.extrude(length)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00672291/gpt_generated.stl")