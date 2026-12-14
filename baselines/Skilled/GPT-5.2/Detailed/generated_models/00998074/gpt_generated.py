
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    bulb_d = 0.358436
    bulb_r = bulb_d / 2.0

    stem_len = 0.192347          # along Y (thin direction)
    stem_w   = 0.592709          # along X
    stem_h   = 7.0 * stem_w      # along Y (long direction)

    overlap = 0.02193            # stem overlaps into the circle by this amount

    hole_d = 0.052367
    hole_r = hole_d / 2.0
    hole_edge_offset = 0.048552  # from the top edge of the rectangle

    thickness = 0.029536         # extrusion depth (+Z)

    # --- Build 2D profile on XY, then extrude ---
    # Place the bulb at origin. Place the stem centered in X, extending in +Y.
    # Bottom of stem is at y = bulb_r - overlap, so it touches/overlaps the bulb slightly.
    stem_bottom_y = bulb_r - overlap
    stem_center_y = stem_bottom_y + stem_h / 2.0

    # Hole: centered in X, located near the top edge of the stem
    hole_y = (stem_bottom_y + stem_h) - hole_edge_offset

    profile = (
        cq.Workplane("XY")
        # bulb
        .circle(bulb_r)
        # stem (added as a second wire, then unioned into a single face on extrude)
        .center(0, stem_center_y)
        .rect(stem_w, stem_h)
        # hole (subtract)
        .center(0, hole_y - stem_center_y)  # move from stem center to hole position
        .circle(hole_r)
        .extrude(thickness, combine=True)
    )

    # The above creates a solid with the hole as an internal "island" only if the
    # circle was added in subtract mode. In fluent API, easiest is to cut after extrude.
    # So: rebuild as unioned solid, then cut the hole.
    solid = (
        cq.Workplane("XY")
        .circle(bulb_r)
        .extrude(thickness)
        .union(
            cq.Workplane("XY")
            .center(0, stem_center_y)
            .rect(stem_w, stem_h)
            .extrude(thickness)
        )
        .faces(">Z").workplane()
        .center(0, hole_y)
        .hole(hole_d)
    )

    final_result = solid
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00998074/gpt_generated.stl")