
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    rect_width  = 90.0          # width of the large rectangle
    rect_height = 60.0          # height ≈ 2/3 of width  (60/90 = 0.667)
    extrude_depth = 15.0        # extrusion thickness

    # Square cutout: ~1/3 of rectangle size
    sq_size = rect_width / 3.0  # 30 mm

    # The square cutout:
    #   - top edge coincident with the center of the rectangle's top edge
    #     → top of square is at y = 0  (rectangle center in local coords)
    #   - extends downward to about the center of the rectangle
    #     → bottom of square is at y = -sq_size  (i.e. 30 mm below center)
    #
    # Rectangle spans:  x: [-45, 45],  y: [-30, 30]  (centered at origin)
    # Square cutout:    x: [-15, 15],  y: [-30,  0]
    #   top edge at y=0 (center of rectangle top edge in y)
    #   bottom edge at y=-30 (center of rectangle in y)

    # Build the profile as a closed wire using line segments
    # Vertices (going counter-clockwise):
    #
    #  (-45, 30) -------- (-15, 30) ---- (15, 30) -------- (45, 30)
    #      |                                                    |
    #      |              [cutout top edge at y=0]              |
    #  (-45,  0) -------- (-15,  0)    (15,  0) -------- (45,  0)
    #      |                  |              |                   |
    #      |              (-15,-30)    (15,-30)                  |
    #      |                  |              |                   |
    #  (-45,-30) ---------------------------------------- (45,-30)

    hw = rect_width  / 2.0   # 45
    hh = rect_height / 2.0   # 30
    hs = sq_size     / 2.0   # 15

    # Outer rectangle corners + notch cutout, traced as a single closed profile
    # Start at bottom-left, go clockwise (CadQuery extrudes CCW profiles, but
    # close() handles winding automatically).
    profile = (
        cq.Workplane("XY")
        .moveTo(-hw, -hh)           # bottom-left
        .lineTo( hw, -hh)           # bottom-right
        .lineTo( hw,  hh)           # top-right
        .lineTo( hs,  hh)           # top edge → right side of notch top
        .lineTo( hs,   0)           # down to notch top-right corner (y=0)
        .lineTo(-hs,   0)           # across notch top
        .lineTo(-hs,  hh)           # up to left side of notch top
        .lineTo(-hw,  hh)           # top-left
        .close()
    )

    final_result = profile.extrude(extrude_depth)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00681999/gpt_generated.stl")