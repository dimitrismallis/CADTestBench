
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Dimensions ---
    base_length = 0.5
    base_width  = 0.75
    base_height = 0.15

    top_length  = 0.5
    top_width   = 0.35
    top_height  = 0.15

    hole_diameter = 0.2

    total_height = base_height + top_height  # 0.30

    # --- Step 1: Create the base (lower) block ---
    # Centered in X and Y, sitting on XY plane (Z from 0 to base_height)
    base = (
        cq.Workplane("XY")
        .rect(base_length, base_width)
        .extrude(base_height)
    )

    # --- Step 2: Create the upper (smaller) block ---
    # The upper block has the same length (0.5) but reduced width (0.35).
    # It is positioned at one end of the base in the Y direction.
    # Base spans Y: -0.375 to +0.375
    # Top block width = 0.35, so it spans 0.35 in Y.
    # "Positioned at one end" → align one edge of top block with one edge of base.
    # Top block Y center offset: -(base_width/2) + (top_width/2) = -0.375 + 0.175 = -0.20
    top_y_offset = -(base_width / 2) + (top_width / 2)  # -0.20

    top_block = (
        cq.Workplane("XY")
        .workplane(offset=base_height)          # start at top of base
        .center(0, top_y_offset)                # shift to one end in Y
        .rect(top_length, top_width)
        .extrude(top_height)
    )

    # --- Step 3: Union base and top block ---
    model = base.union(top_block)

    # --- Step 4: Drill circular hole through center of upper block ---
    # Hole center in XY: x=0, y=top_y_offset (center of upper block)
    # Hole should pass through both blocks (full total_height)
    hole_x = 0.0
    hole_y = top_y_offset

    model = (
        model
        .faces(">Z")                            # top face of upper block
        .workplane()
        .center(hole_x, hole_y)                 # center of upper block
        .circle(hole_diameter / 2)
        .cutBlind(-total_height)                # cut through both layers
    )

    # --- Step 5: Center the entire model at the origin ---
    # Current bounding box center:
    bb = model.val().BoundingBox()
    cx = (bb.xmin + bb.xmax) / 2
    cy = (bb.ymin + bb.ymax) / 2
    cz = (bb.zmin + bb.zmax) / 2

    model = model.translate((-cx, -cy, -cz))

    return model

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00998843/gpt_generated.stl")