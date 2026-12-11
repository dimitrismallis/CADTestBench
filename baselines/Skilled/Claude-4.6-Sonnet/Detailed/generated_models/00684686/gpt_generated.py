
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    # Outer rectangle dimensions
    outer_length = 0.231564   # X dimension
    outer_width  = 0.028954   # Y dimension
    outer_height = 0.926255   # Z (extrusion height)

    # Inner (hole) rectangle dimensions
    inner_length = 0.12897    # X dimension of hole
    inner_height = 0.479215   # Z dimension (depth of hole cut)

    # Gap between bottom of hole and bottom of outer solid
    bottom_gap = 0.005463

    # Translation offset
    tx, ty, tz = -0.050509, -0.014477, 0.286873

    # --- Build the outer solid ---
    # Box centered at origin in XY, extending from Z=0 to Z=outer_height
    outer = (
        cq.Workplane("XY")
        .rect(outer_length, outer_width)
        .extrude(outer_height)
    )

    # --- Cut the inner rectangular hole ---
    # The outer solid is centered at (0, 0, outer_height/2) since extrude goes up
    # The hole starts at Z = bottom_gap (from the bottom face at Z=0)
    # and extends inner_height upward.
    # We need to place the workplane at Z = bottom_gap + inner_height/2
    # so the rectangle is centered there, then cut downward/upward.
    #
    # Strategy: place workplane at the bottom face (Z=0), offset by bottom_gap,
    # then extrude the inner rect upward by inner_height as a cut.

    # The outer solid bottom is at Z = -outer_height/2 (since box is centered).
    # Wait — .rect().extrude() with default centered=True for rect but extrude goes +Z.
    # Actually: .rect() is centered at workplane origin (0,0,0), extrude goes +Z by default.
    # So solid spans Z: 0 to outer_height, XY centered at 0.
    # Bottom face is at Z=0, top face at Z=outer_height.

    # Place workplane at Z = bottom_gap (offset from bottom face)
    # The inner rect is centered in XY (same center as outer), height = inner_height
    # Cut upward by inner_height

    result = (
        outer
        .faces("<Z")           # bottom face at Z=0
        .workplane(offset=bottom_gap)   # move workplane up by bottom_gap
        .rect(inner_length, outer_width)  # inner rect, full Y width (or use inner width)
        .cutBlind(inner_height)           # cut upward into the solid
    )

    # --- Translate the entire part ---
    result = result.translate((tx, ty, tz))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00684686/gpt_generated.stl")