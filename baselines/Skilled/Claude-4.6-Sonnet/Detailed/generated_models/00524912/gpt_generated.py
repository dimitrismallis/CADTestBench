
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    # Larger rectangle (door panel)
    large_length = 0.416808
    large_width  = 0.033235
    large_height = 0.75

    # Smaller rectangle (hinge)
    small_length = 0.211685
    small_width  = 0.065736
    small_height = 0.411987

    # Padding from base of larger rectangle
    padding = 0.0065309

    # --- Larger rectangle (door panel) in X-Y plane, extruded in Z ---
    # Centered at origin in X and Y, base at Z=0
    door = (
        cq.Workplane("XY")
        .rect(large_length, large_width)
        .extrude(large_height)
    )

    # --- Smaller rectangle (hinge) ---
    # The hinge is rotated 90 degrees around Z-axis, so its length runs along Y
    # and its width runs along X.
    # It should connect at one edge of the larger rectangle.
    # The larger rectangle spans X: [-large_length/2, large_length/2]
    # The larger rectangle spans Y: [-large_width/2, large_width/2]
    #
    # The hinge is rotated 90° around Z, so:
    #   hinge length (0.211685) runs along Y direction
    #   hinge width  (0.065736) runs along X direction
    #
    # Connection at one edge: the hinge's edge in X aligns with the edge of the door.
    # Door edge in Y: large_width/2
    # Hinge center in Y: large_width/2 + small_length/2  (connected at edge)
    # But we want them connected, so hinge edge touches door edge:
    # hinge_center_y = large_width/2 + small_length/2
    #
    # Actually, "connected at one edge" means the hinge shares an edge with the door.
    # The hinge rotated 90° has its length along Y.
    # Door occupies Y: [-large_width/2, +large_width/2]
    # Hinge should be adjacent: hinge center Y = large_width/2 + small_length/2
    #
    # For Z: hinge height = small_height, with padding from base of larger rectangle
    # hinge base Z = padding, hinge center Z = padding + small_height/2

    hinge_center_x = 0.0
    hinge_center_y = large_width / 2.0 + small_length / 2.0
    hinge_center_z = padding + small_height / 2.0

    # Create hinge: rect with small_length along Y (after 90° rotation around Z)
    # Before rotation: rect(small_length, small_width) has length along X, width along Y
    # After 90° rotation around Z: length goes along Y, width goes along X
    # So we create rect(small_length, small_width) and rotate 90° around Z

    hinge = (
        cq.Workplane("XY")
        .center(hinge_center_x, hinge_center_y)
        .rect(small_length, small_width)
        .extrude(small_height)
        .rotate((0, 0, 0), (0, 0, 1), 90)
        .translate((0, 0, padding))
    )

    # After rotation 90° around Z:
    # The rect originally has length along X and width along Y.
    # After 90° rotation: length goes along Y, width goes along X.
    # But the center was set before rotation, so we need to recalculate.
    # Let's rebuild more carefully:

    # Create hinge centered at origin first, then position it
    hinge = (
        cq.Workplane("XY")
        .rect(small_length, small_width)
        .extrude(small_height)
    )

    #

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00524912/gpt_generated.stl")