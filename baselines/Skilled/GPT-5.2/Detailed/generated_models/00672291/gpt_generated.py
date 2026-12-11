
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (given in "units"; CadQuery assumes mm, so we keep raw values) ---
    main_length = 0.75   # along X
    main_height = 0.30   # along Y (height of the L profile)
    thickness   = 0.015  # extrusion thickness along Z (also the "main body's width")

    top_ext_width  = 0.15      # horizontal leg thickness (along Y) at the top
    top_ext_height = thickness # vertical thickness of the top extension (equals main body's width)

    # L-shape 2D profile in the XY plane:
    # Outer rectangle: main_length x main_height
    # Remove inner rectangle to form an L:
    #   inner starts at (thickness, 0) and goes to (main_length, main_height - top_ext_width)
    # This leaves:
    #   - a vertical leg of thickness 'thickness' on the left
    #   - a top horizontal leg of thickness 'top_ext_width'
    l_profile = (
        cq.Workplane("XY")
        .moveTo(0, 0)
        .lineTo(main_length, 0)
        .lineTo(main_length, main_height)
        .lineTo(0, main_height)
        .close()
        .moveTo(thickness, 0)
        .lineTo(main_length, 0)
        .lineTo(main_length, main_height - top_ext_width)
        .lineTo(thickness, main_height - top_ext_width)
        .close()
        .cutThruAll()  # cuts the inner loop from the outer loop to make an L-shaped face
    )

    # The above creates a solid if there is a context solid; instead, we want a face.
    # So build the L face using a Sketch (more robust for "outer minus inner"), then extrude.
    s = (
        cq.Sketch()
        .rect(main_length, main_height)  # centered; we'll move it so lower-left is at (0,0)
        .moved(cq.Location(cq.Vector(main_length/2, main_height/2, 0)))
    )

    # Replace with explicit outer/inner using Sketch boolean:
    outer = cq.Sketch().polygon(4, 1)  # placeholder to keep structure simple

    # Build L face cleanly:
    l_face = (
        cq.Workplane("XY")
        .moveTo(0, 0)
        .lineTo(main_length, 0)
        .lineTo(main_length, main_height)
        .lineTo(0, main_height)
        .close()
        .moveTo(thickness, 0)
        .lineTo(thickness, main_height - top_ext_width)
        .lineTo(main_length, main_height - top_ext_width)
        .lineTo(main_length, 0)
        .close()
        .wire()          # outer wire is first; inner wire is second
        .toPending()     # ensure wires are pending for face creation
    )

    # Create face from the two wires (outer + inner) and extrude
    # CadQuery will interpret multiple closed wires as a face with holes.
    result = (
        cq.Workplane("XY")
        .add(l_face.objects)   # add the pending wires
        .combineWires()
        .toPending()
        .extrude(thickness)
    )

    # Add the "top extension" as a small vertical lip on the top edge:
    # width along X = main_length, height along Y = top_ext_height, placed at the very top.
    # (This creates a thin strip at the top, matching the description.)
    top_extension = (
        cq.Workplane("XY")
        .rect(main_length, top_ext_height, centered=False)
        .translate((0, main_height - top_ext_height, thickness))  # sit on top of the extruded L
        .extrude(thickness)
    )

    final_result = result.union(top_extension)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00672291/gpt_generated.stl")