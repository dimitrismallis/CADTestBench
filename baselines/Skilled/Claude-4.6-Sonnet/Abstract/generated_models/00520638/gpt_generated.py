
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define the letter "R" using a Sketch with line segments and arcs
    # The R consists of:
    # 1. A vertical stem on the left
    # 2. A bump (D-shape) on the upper right
    # 3. A diagonal leg going down-right

    extrude_depth = 5.0

    # Key dimensions
    total_height = 100.0
    total_width  = 70.0
    stem_width   = 15.0
    bump_height  = total_height * 0.5   # top half is the bump
    bump_radius  = (bump_height / 2.0)  # radius of the semicircle
    inner_radius = bump_radius - stem_width
    leg_tip_x    = total_width
    leg_tip_y    = 0.0

    # We'll build the outline as a closed wire using the Sketch API
    # Points are defined in 2D (x, y)

    # Outer outline of R (counter-clockwise):
    # Start at bottom-left of stem
    # Go up the left side
    # Across the top
    # Around the outer bump (semicircle)
    # Back to the notch
    # Down the diagonal leg
    # Close at bottom-right of stem

    # Outer bump center
    bump_cx = stem_width
    bump_cy = total_height - bump_radius  # = total_height/2

    # Key x-coordinates
    inner_bump_right = stem_width + inner_radius  # rightmost point of inner bump

    # The notch (where bump meets leg) is at y = bump_cy = total_height/2
    notch_y = bump_cy  # = 50

    s = (
        cq.Sketch()
        # Outer profile of R
        .segment((0, 0), (0, total_height))                          # left side up
        .segment((0, total_height), (stem_width, total_height))      # top-left horizontal
        # Outer semicircle arc: from top-right of stem, around, back to notch level
        .arc(
            (stem_width, total_height),
            (stem_width + bump_radius, bump_cy),
            (stem_width, notch_y)
        )
        # Diagonal leg: from notch down to bottom-right tip
        .segment((stem_width, notch_y), (leg_tip_x, leg_tip_y))
        # Bottom of leg to bottom-right of stem
        .segment((leg_tip_x, leg_tip_y), (stem_width + stem_width * 0.6, notch_y - stem_width * 1.1))
        # Inner notch cutback
        .segment((stem_width + stem_width * 0.6, notch_y - stem_width * 1.1),
                 (stem_width, notch_y - stem_width))
        # Inner arc (hole of the bump) going back up
        .arc(
            (stem_width, notch_y - stem_width),
            (stem_width + inner_radius, bump_cy),
            (stem_width, total_height - stem_width)
        )
        # Back along inner top
        .segment((stem_width, total_height - stem_width), (stem_width, total_height - stem_width))
        # Down inner left side of stem
        .segment((stem_width, total_height - stem_width), (stem_width, 0))
        # Close bottom
        .segment((stem_width, 0), (0, 0))
        .assemble(tag="face")
    )

    result = cq.Workplane("XY").placeSketch(s).extrude(extrude_depth)
    return result


final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00520638/gpt_generated.stl")