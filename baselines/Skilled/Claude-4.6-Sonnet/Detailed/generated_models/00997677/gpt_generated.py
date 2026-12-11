
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    base_length = 1.5
    base_width = 0.75
    base_height = 0.034954

    col_length = 0.35911
    col_width = 0.581568
    margin = 0.055864
    col_height = 0.699153

    # --- Base (tabletop of the inverted table) ---
    base = cq.Workplane("XY").rect(base_length, base_width).extrude(base_height)

    # --- Column positions ---
    # Columns are placed symmetrically at each end along the length axis
    # Margin from the edge of the base rectangle along the length direction
    # Center of each column along X:
    # The base extends from -base_length/2 to +base_length/2 along X
    # Column center X = ±(base_length/2 - margin - col_length/2)
    col_x_offset = base_length / 2 - margin - col_length / 2

    # Columns are centered along Y (width direction)
    col_y_offset = 0.0

    # Columns sit on top of the base (at z = base_height) and extrude upward
    # We create them on the top face of the base

    # Column 1 (positive X side)
    col1 = (
        cq.Workplane("XY")
        .workplane(offset=base_height)
        .center(col_x_offset, col_y_offset)
        .rect(col_length, col_width)
        .extrude(col_height)
    )

    # Column 2 (negative X side)
    col2 = (
        cq.Workplane("XY")
        .workplane(offset=base_height)
        .center(-col_x_offset, col_y_offset)
        .rect(col_length, col_width)
        .extrude(col_height)
    )

    # --- Combine all parts ---
    assembly = base.union(col1).union(col2)

    # --- Translate so that the base of the columns aligns with the bottom of the base rectangle ---
    # Currently:
    #   - Base bottom is at z = 0
    #   - Base top is at z = base_height
    #   - Columns go from z = base_height to z = base_height + col_height
    #
    # For an inverted table, we want the columns (legs) to point downward.
    # "Base of the columns aligns with the bottom of the base rectangle" means
    # the column tops (free ends) should be at z = 0 (bottom of base),
    # i.e., translate down by -(base_height + col_height) so columns start at z=0
    # and base sits on top.
    #
    # Translate so the bottom of the base rectangle is at z = col_height
    # and the base of the columns (where they meet the base) is at z = col_height,
    # and the column bottoms (free ends) are at z = 0.
    #
    # Translation: move everything down by base_height so that:
    #   - Column bases (at z=base_height) move to z=0
    #   - Base bottom (at z=0) moves to z=-base_height
    # This aligns the base of the columns with z=0 (bottom of base rectangle level)
    #
    # Actually: "base of the columns aligns with the bottom of the base rectangle"
    # means the junction between columns and base should be at z=0.
    # Currently junction is at z=base_height. Translate by -base_height.

    translation_z = -base_height
    final_result = assembly.translate((0, 0, translation_z))

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00997677/gpt_generated.stl")