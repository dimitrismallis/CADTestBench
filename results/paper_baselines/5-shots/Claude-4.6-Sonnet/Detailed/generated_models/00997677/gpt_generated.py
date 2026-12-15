
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Base dimensions
    base_length = 1.5
    base_width = 0.75
    base_height = 0.034954

    # Column dimensions
    col_length = 0.35911
    col_width = 0.581568
    col_height = 0.699153

    # Margin from edge of base rectangle
    margin = 0.055864

    # Create the base plate
    base = (
        cq.Workplane("XY")
        .box(base_length, base_width, base_height, centered=True)
    )

    # The columns are placed symmetrically at each end of the larger rectangle
    # "Each end" means along the length (X) direction
    # Margin from the edge of the base rectangle along X direction
    # Column center X position:
    # The base extends from -base_length/2 to +base_length/2
    # Column edge is at margin from the base edge, so column center is at:
    # base_length/2 - margin - col_length/2
    col_x = base_length / 2 - margin - col_length / 2

    # Columns are centered in Y direction (width)
    col_y = 0.0

    # Columns sit on top of the base (base top face is at base_height/2)
    # and protrude upward
    col_z_center = base_height / 2 + col_height / 2

    # Create left column
    col_left = (
        cq.Workplane("XY")
        .box(col_length, col_width, col_height, centered=True)
        .translate((-col_x, col_y, col_z_center))
    )

    # Create right column
    col_right = (
        cq.Workplane("XY")
        .box(col_length, col_width, col_height, centered=True)
        .translate((col_x, col_y, col_z_center))
    )

    # Combine base and columns
    assembly = base.union(col_left).union(col_right)

    # Translate the entire assembly so that the base of the columns
    # aligns with the bottom of the base rectangle (Z=0 at bottom of base)
    # Currently, bottom of base is at -base_height/2
    # We want the bottom of columns (which is at base_height/2 - col_height... wait)
    # The columns start at base_height/2 (top of base) and go up to base_height/2 + col_height
    # The base of the columns is at base_height/2
    # We want the base of the columns to align with the bottom of the base rectangle
    # Bottom of base rectangle is at -base_height/2
    # So we need to shift down by: base_height/2 - (-base_height/2) = base_height
    # But actually, for an "inverted table", the columns point downward
    # Let's translate so column bases align with bottom of base, then flip

    # For an inverted table: flip the assembly upside down
    # The table top (base plate) should be at the bottom, columns pointing down
    # Currently columns point up from the base plate
    # To make it inverted: rotate 180 degrees around X axis

    # After rotation, the base plate top (originally at +base_height/2) becomes bottom
    # and columns point downward

    # Let's build it as inverted from the start:
    # Base plate centered at Z=0
    # Columns hang below the base plate

    # Rebuild with inverted orientation
    base2 = (
        cq.Workplane("XY")
        .box(base_length, base_width, base_height, centered=True)
    )

    # Columns hang below: center at -(base_height/2 + col_height/2)
    col_z_inv = -(base_height / 2 + col_height / 2)

    col_left2 = (
        cq.Workplane("XY

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00997677/gpt_generated.stl")