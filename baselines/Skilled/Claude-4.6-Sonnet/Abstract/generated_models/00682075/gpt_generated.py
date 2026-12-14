
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    # Base (step 1) dimensions
    base_width  = 90.0
    base_height = 20.0

    # Step 2 dimensions
    step2_width  = 60.0
    step2_height = 20.0

    # Step 3 (top) dimensions
    step3_width  = 30.0
    step3_height = 20.0

    # Depth (extrusion length)
    depth = 60.0

    # Each step is centred horizontally, so the inset on each side is:
    # (base_width - step2_width) / 2  and  (step2_width - step3_width) / 2

    inset1 = (base_width  - step2_width) / 2   # 15
    inset2 = (step2_width - step3_width) / 2   # 15

    # --- Build the 2-D side profile as a closed wire ---
    # We trace the outline counter-clockwise starting from the
    # bottom-left corner of the base.
    #
    # Coordinate layout (Y = up, X = right):
    #
    #        x2l      x2r
    #    x3l  |  x3l   |  x3r
    #     |   |   |    |   |
    #     +---+   +----+   +---+   ← y3_top  (top of step 3)
    #     |                   |
    #     +-------+   +-------+   ← y2_top  (top of step 2 / base of step 3)
    #             |   |
    #     +-------+   +-------+   ← y1_top  (top of step 1 / base of step 2)  -- wait, let me redo
    #
    # Simpler: trace the staircase outline.
    #
    #  x=0                        x=base_width
    #  |                               |
    #  +-------------------------------+  y = 0          (bottom of base)
    #  |                               |
    #  +-------------------------------+  y = base_height (top of base / bottom of step2)
    #         |               |
    #         +-inset1-+  +-inset1-+
    #         |               |
    #         +---------------+  y = base_height + step2_height
    #              |     |
    #              +-----+  y = base_height + step2_height + step3_height

    x0  = 0.0
    x1  = base_width

    x2l = inset1
    x2r = base_width - inset1

    x3l = inset1 + inset2
    x3r = base_width - inset1 - inset2

    y0  = 0.0
    y1  = base_height
    y2  = base_height + step2_height
    y3  = base_height + step2_height + step3_height

    # Trace outline starting at bottom-left, going clockwise
    # (CadQuery will close and extrude correctly either way)
    profile = (
        cq.Workplane("XY")
        .moveTo(x0, y0)          # bottom-left of base
        .lineTo(x1, y0)          # bottom-right of base
        .lineTo(x1, y1)          # top-right of base
        .lineTo(x2r, y1)         # step down to step-2 right shoulder
        .lineTo(x2r, y2)         # top-right of step 2
        .lineTo(x3r, y2)         # step down to step-3 right shoulder
        .lineTo(x3r, y3)         # top-right of step 3
        .lineTo(x3l, y3)         # top-left of step 3
        .lineTo(x3l, y2)         # step down to step

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00682075/gpt_generated.stl")