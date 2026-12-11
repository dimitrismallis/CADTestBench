
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    rect_length = 80.0   # long dimension of the rectangle
    rect_width  = 30.0   # short dimension of the rectangle
    rect_height = 5.0    # extrusion height (small amount)

    sq_size     = 10.0   # side length of each square cutout
    corner_r    = 2.0    # fillet radius on square cutouts
    cut_depth   = rect_height  # cut all the way through

    # --- Base rectangular plate ---
    plate = (
        cq.Workplane("XY")
        .rect(rect_length, rect_width)
        .extrude(rect_height)
    )

    # The rectangle is centered at the origin.
    # The two corners along the longer edge (±X) that we target:
    #   Corner 1: (+rect_length/2, +rect_width/2)  → top-right
    #   Corner 2: (+rect_length/2, -rect_width/2)  → bottom-right
    # (both on the +X / right end of the long edge)

    half_l = rect_length / 2.0
    half_w = rect_width  / 2.0
    half_s = sq_size     / 2.0

    # Center of square cutout 1 (top-right corner)
    cx1 = half_l - half_s
    cy1 = half_w - half_s

    # Center of square cutout 2 (bottom-right corner)
    cx2 = half_l - half_s
    cy2 = -(half_w - half_s)

    # --- Square cutout 1 (top-right corner) ---
    plate = (
        plate
        .faces(">Z")
        .workplane()
        .center(cx1, cy1)
        .rect(sq_size, sq_size)
        .cutBlind(-cut_depth)
    )

    # --- Square cutout 2 (bottom-right corner) ---
    plate = (
        plate
        .faces(">Z")
        .workplane()
        .center(cx2, cy2)
        .rect(sq_size, sq_size)
        .cutBlind(-cut_depth)
    )

    # --- Fillet the vertical edges of each square cutout ---
    # The cutout edges run parallel to Z; select them by proximity.
    # We fillet all |Z edges that belong to the cutout walls.
    # Strategy: fillet edges that are parallel to Z and whose
    # bounding-box centre falls within the cutout regions.

    from cadquery import selectors

    def is_cutout_edge(edge):
        """Return True if this Z-parallel edge is inside a cutout region."""
        bb = edge.BoundingBox()
        ex = (bb.xmin + bb.xmax) / 2.0
        ey = (bb.ymin + bb.ymax) / 2.0
        in_cut1 = (abs(ex - cx1) <= half_s + 0.1) and (abs(ey - cy1) <= half_s + 0.1)
        in_cut2 = (abs(ex - cx2) <= half_s + 0.1) and (abs(ey - cy2) <= half_s + 0.1)
        return in_cut1 or in_cut2

    # Collect the Z-parallel cutout edges
    all_z_edges = plate.edges("|Z").vals()
    cutout_edges = [e for e in all_z_edges if is_cutout_edge(e)]

    if cutout_edges:
        plate = plate.edges(selectors.NearestToPointSelector((cx1, cy1, rect_height / 2)))
        # Use a direct approach: select and fillet each cutout edge set
        # Reset and use a custom selector approach via .edges() filter
        plate = (
            cq.Workplane("XY")
            .add(plate.findSol

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00998088/gpt_generated.stl")