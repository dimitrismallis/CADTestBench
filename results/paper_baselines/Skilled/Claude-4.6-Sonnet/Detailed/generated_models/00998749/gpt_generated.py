
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    base_width   = 0.440093   # X dimension of base
    base_height  = 0.143395   # Y dimension of base (≈ half of width)
    base_depth   = 0.143395   # Z extrusion depth of base

    wall_height  = 0.131228   # Z extrusion height of walls

    # Outer wall dimensions match the base
    outer_w = base_width       # X
    outer_h = base_height      # Y  (note: prompt says "height" for the rect)

    # Inner wall dimensions
    inner_w = 0.382387         # X  (inner width)
    inner_l = 0.721321         # Y  (inner length — but capped to outer_h below)

    fillet_r = 0.017381        # inner corner fillet radius

    # Translation offsets
    tx = base_width  / 2 - 0.030417
    ty = base_height / 2 - 0.030417 + 0.001564
    tz = base_depth  / 2

    # --- Build the base ---
    base = (
        cq.Workplane("XY")
        .rect(base_width, base_height)
        .extrude(base_depth)
    )

    # --- Build the walls on top of the base ---
    # The wall profile is the area between the outer and inner rectangles.
    # We use the Sketch API to create two concentric rectangles and subtract
    # the inner one (with filleted corners) from the outer one.

    # Clamp inner_l to outer_h so the inner rect fits inside the outer rect
    inner_h = min(inner_l, outer_h)

    wall_sketch = (
        cq.Sketch()
        .rect(outer_w, outer_h)                          # outer rectangle (additive)
        .rect(inner_w, inner_h, mode="s")                # inner rectangle (subtractive)
    )

    # Apply fillet to the inner corners.
    # We rebuild using vertices of the inner rect manually via Workplane approach
    # because Sketch fillet after subtraction can be tricky.
    # Instead, we'll use the Workplane fluent API with wire operations.

    # Outer wire
    outer_wire = cq.Workplane("XY").rect(outer_w, outer_h)

    # Inner wire with filleted corners — build as a closed wire
    hw = inner_w / 2
    hh = inner_h / 2
    r  = fillet_r

    inner_profile = (
        cq.Workplane("XY")
        .moveTo(-hw + r,  hh)
        .hLineTo( hw - r)
        .tangentArcPoint(( hw,  hh - r), relative=False)
        .vLineTo(-hh + r)
        .tangentArcPoint(( hw - r, -hh), relative=False)
        .hLineTo(-hw + r)
        .tangentArcPoint((-hw, -hh + r), relative=False)
        .vLineTo( hh - r)
        .tangentArcPoint((-hw + r,  hh), relative=False)
        .close()
    )

    # Combine: extrude outer rect, then cut inner profile through
    walls = (
        cq.Workplane("XY")
        .workplane(offset=base_depth)
        .rect(outer_w, outer_h)
        .extrude(wall_height)
    )

    # Cut the inner rounded rectangle from the walls
    inner_cut = (
        cq.Workplane("XY")
        .workplane(offset=base_depth)
        .moveTo(-hw + r,  hh)
        .hLineTo( hw - r)
        .tangentArcPoint(( hw,  hh - r), relative=False)
        .vLineTo(-hh + r)
        .tangentA

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00998749/gpt_generated.stl")