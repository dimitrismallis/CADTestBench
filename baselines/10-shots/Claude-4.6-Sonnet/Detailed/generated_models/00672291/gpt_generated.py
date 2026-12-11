
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    main_length = 0.75   # length along X
    main_width  = 0.015  # thickness of the vertical web
    main_height = 0.3    # height of the main body

    ext_width   = 0.15   # width of the top horizontal extension
    ext_height  = main_width  # thickness of the top extension = main body width

    # Draw the L-shape profile in the XZ plane (extruded along Y)
    # The L consists of:
    #   - Vertical web: main_width wide (X) x main_height tall (Z)
    #   - Top horizontal flange: ext_width wide (X) x ext_height tall (Z)
    #     sitting on top of the vertical web

    # Vertices of the L-shape (2D, in XZ):
    # Starting at origin, going counter-clockwise:
    # (0,0) -> (main_width, 0) -> (main_width, main_height) ->
    # (ext_width, main_height) -> (ext_width, main_height + ext_height) ->
    # (0, main_height + ext_height) -> back to (0,0)

    pts = [
        (0,                0),
        (main_width,       0),
        (main_width,       main_height),
        (ext_width,        main_height),
        (ext_width,        main_height + ext_height),
        (0,                main_height + ext_height),
    ]

    result = (
        cq.Workplane("XZ")
        .polyline(pts)
        .close()
        .extrude(main_length)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00672291/gpt_generated.stl")