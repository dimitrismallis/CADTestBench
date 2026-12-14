
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define the letter "R" as a 2D profile using line segments and arcs
    # The R consists of:
    # 1. A vertical stem on the left
    # 2. A bump (half-circle / D-shape) on the upper right
    # 3. A diagonal leg going to the lower right

    # Dimensions
    height     = 100.0
    width      = 60.0
    stem_w     = 12.0   # width of the vertical stem
    bump_h     = 50.0   # height of the bump (upper half)
    bump_r     = (width - stem_w) / 2.0   # radius of the bump arc
    leg_thick  = 12.0   # thickness of the diagonal leg
    extrude_d  = 20.0   # extrusion depth

    # We'll build the outline as a closed wire using a series of points + arc

    # Key x-coordinates
    x0 = 0.0          # left edge of stem
    x1 = stem_w       # right edge of stem / inner left of bump
    x2 = x1 + 2 * bump_r  # right extent of bump = width

    # Key y-coordinates
    y0 = 0.0          # bottom
    y1 = bump_h - stem_w  # bottom of bump inner cutout
    y2 = bump_h        # top of bump / mid height
    y3 = height        # top

    # Arc center for the outer bump
    arc_cx_outer = x1 + bump_r
    arc_cy       = bump_h - bump_r   # = bump_h - bump_r

    # Arc center for the inner bump (same center, smaller radius)
    inner_r = bump_r - stem_w

    # Diagonal leg: from the bottom-right of the bump cutout to bottom-right corner
    # The leg starts at approximately (x1, y1) going down-right to (width, 0)
    # We need to offset this to give it thickness

    # Leg start point (inner, top of leg at bump bottom)
    leg_top_inner_x = x1
    leg_top_inner_y = y1

    # Leg end point (outer bottom right)
    leg_bot_outer_x = width
    leg_bot_outer_y = y0

    # Direction vector of leg center line
    dx = leg_bot_outer_x - leg_top_inner_x
    dy = leg_bot_outer_y - leg_top_inner_y
    length = math.sqrt(dx*dx + dy*dy)
    nx = -dy / length   # normal (perpendicular, pointing "right" of direction)
    ny =  dx / length

    # Offset the leg by leg_thick/2 on each side
    half = leg_thick / 2.0

    # Four corners of the leg parallelogram
    lp1x = leg_top_inner_x - half * nx;  lp1y = leg_top_inner_y - half * ny
    lp2x = leg_top_inner_x + half * nx;  lp2y = leg_top_inner_y + half * ny
    lp3x = leg_bot_outer_x + half * nx;  lp3y = leg_bot_outer_y + half * ny
    lp4x = leg_bot_outer_x - half * nx;  lp4y = leg_bot_outer_y - half * ny

    # ── Build the R outline as individual closed faces then union them ──

    # 1. Vertical stem  (full height rectangle)
    stem = (
        cq.Workplane("XY")
        .moveTo(x0, y0)
        .lineTo(x1, y0)
        .lineTo(x1, y3)
        .lineTo(x0, y3)
        .close()
        .extrude(extrude_d)
    )

    # 2. Top horizontal bar (connects stem to bump top)
    top_bar

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00520638/gpt_generated.stl")