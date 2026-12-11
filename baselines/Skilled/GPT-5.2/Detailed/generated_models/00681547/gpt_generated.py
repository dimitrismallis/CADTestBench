
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    box_len = 0.043025   # X dimension
    box_wid = 0.985934   # Y dimension
    extrude_h = 1.39258  # Z extrusion

    # Cut definitions from prompt
    # "remaining top edge lengths are equal to the height of the box minus 1.19693 units"
    # Interpreting "height of the box" as the rectangle's width in Y (since it's a 2D sketch).
    top_edge_len = box_wid - 1.19693

    # "width of each cut from the side edges should be half of the difference between the box width and 0.563939 units"
    cut_from_side = 0.5 * (box_wid - 0.563939)

    # Guard against negative/degenerate geometry; keep model buildable
    top_edge_len = max(0.0, top_edge_len)
    cut_from_side = max(0.0, cut_from_side)

    # Build an irregular hexagon by starting with a rectangle and chamfering the two top corners.
    # For a rectangle centered at origin:
    # - Top edge is at y = +box_wid/2, spanning x in [-box_len/2, +box_len/2]
    # - Chamfering the top vertices with length along the top edge = (box_len - top_edge_len)/2
    # - Chamfering length down the side edges = cut_from_side
    chamfer_along_top = max(0.0, (box_len - top_edge_len) / 2.0)
    chamfer_down_side = cut_from_side

    # Create base rectangle, then cut off the two top corners via chamfer on the two top vertices
    profile = (
        cq.Workplane("XY")
        .rect(box_len, box_wid)
        .vertices(">Y")
        .chamfer(chamfer_along_top, chamfer_down_side)
    )

    final_result = profile.extrude(extrude_h)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00681547/gpt_generated.stl")