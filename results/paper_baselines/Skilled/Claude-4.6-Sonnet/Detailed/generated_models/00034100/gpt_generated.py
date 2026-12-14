
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    block_length = 0.47368   # X dimension
    block_width  = 0.31579   # Y dimension
    block_height = 0.75      # Z dimension

    cyl_diameter = 0.196206
    cyl_radius   = cyl_diameter / 2.0

    # The top of the cylinder is 0.146132 below the top surface
    # So the cylinder occupies from z = block_height - 0.146132 downward
    # We want to cut through the block, so we extrude the cylinder from
    # the top of the hole all the way through the block bottom.
    cyl_top_z    = block_height - 0.146132   # z-level of cylinder top
    # Cylinder cuts from cyl_top_z down through the block (to z=0)
    cyl_cut_depth = cyl_top_z  # depth from cyl_top_z to bottom of block

    slit_width   = 0.007895
    slit_depth   = 0.196132   # depth from top surface downward

    # --- Build the rectangular block ---
    block = (
        cq.Workplane("XY")
        .box(block_length, block_width, block_height, centered=(True, True, False))
    )

    # --- Cut the circular hole ---
    # The cylinder is centered at the midpoint of the rectangle (x=0, y=0)
    # It starts at cyl_top_z and goes down through the block
    cyl_cutter = (
        cq.Workplane("XY")
        .workplane(offset=cyl_top_z)
        .circle(cyl_radius)
        .extrude(cyl_cut_depth)
    )

    block = block.cut(cyl_cutter)

    # --- Cut the slit ---
    # The slit extends from the top surface (z = block_height) down to
    # z = block_height - slit_depth.
    # It runs from the center of the circular hole to the shorter edge
    # of the rectangle (the +Y or -Y edge, since block_width < block_length).
    # "Shorter edge" means the edge along the width direction (Y axis).
    # The slit goes from x=0 (center) to x = +block_length/2 (longer edge)
    # Actually, re-reading: slit extends from top of circular hole to the
    # shorter edge. The shorter edges are the ones with length = block_width
    # (the edges parallel to Y axis at x = ±block_length/2).
    # The slit is a thin cut: width=slit_width (in Y), extending in X
    # from the hole center to the +X shorter edge.

    # Slit rectangle: centered in Y at y=0, width=slit_width
    # In X: from 0 (hole center) to block_length/2 (right edge)
    slit_x_start = 0.0
    slit_x_end   = block_length / 2.0
    slit_x_len   = slit_x_end - slit_x_start
    slit_x_center = slit_x_start + slit_x_len / 2.0

    slit_cutter = (
        cq.Workplane("XY")
        .workplane(offset=block_height - slit_depth)
        .center(slit_x_center, 0)
        .rect(slit_x_len, slit_width)
        .extrude(slit_depth)
    )

    block = block.cut(slit_cutter)

    return block

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00034100/gpt_generated.stl")