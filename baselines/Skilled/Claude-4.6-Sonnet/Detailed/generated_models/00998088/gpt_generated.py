
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    main_length = 1.5
    main_width  = 0.413793
    main_height = 0.031034

    # Cutout dimensions
    cutout_length = (main_length - 1.28276) / 2   # ≈ 0.10862
    cutout_width  = main_width - 0.31034           # ≈ 0.103453

    fillet_radius = 0.025

    # --- Main rectangular plate ---
    base = (
        cq.Workplane("XY")
        .rect(main_length, main_width)
        .extrude(main_height)
    )

    # --- Cutout placement ---
    # The cutouts sit at the two short ends of the plate, flush with the outer edges.
    # Each cutout is centered in Y (full width minus the strip), and positioned
    # so its outer edge aligns with the main rectangle's outer edge in X.

    # X center of each cutout:
    #   Left cutout:  from x = -main_length/2  to x = -main_length/2 + cutout_length
    #   Right cutout: from x =  main_length/2 - cutout_length  to x = main_length/2
    cutout_x_offset = main_length / 2 - cutout_length / 2   # ≈ 0.69569

    # Y center of each cutout:
    # The cutout spans the full width minus the bottom strip (0.31034),
    # so it starts at the top edge (main_width/2) and goes down by cutout_width.
    # Center in Y = main_width/2 - cutout_width/2
    cutout_y_offset = main_width / 2 - cutout_width / 2     # ≈ 0.103797

    def make_cutout(x_center, y_center):
        """Create a cutout solid (box) with two inner corners filleted."""
        # Build the cutout profile as a sketch with fillets on the two inner corners
        # The inner corners are the ones facing the center of the plate.
        # We'll build the profile manually to fillet only the inner corners.

        # Half dimensions
        hl = cutout_length / 2
        hw = cutout_width / 2

        # Corners (local coords, CCW from bottom-left):
        # For the LEFT cutout, the inner corners (toward plate center) are the RIGHT corners.
        # For the RIGHT cutout, the inner corners are the LEFT corners.
        # We'll build a generic profile and fillet the two corners on the "inner" side.

        # Build profile with all 4 corners, then fillet the two inner ones.
        # We use a wire-based approach: draw the rectangle, extrude, then fillet
        # only the vertical edges on the inner side.

        cutout_solid = (
            cq.Workplane("XY")
            .center(x_center, y_center)
            .rect(cutout_length, cutout_width)
            .extrude(main_height)
        )
        return cutout_solid

    # Build left cutout solid and fillet inner (right-side) vertical edges
    left_x  = -cutout_x_offset
    right_x =  cutout_x_offset
    cy      =  cutout_y_offset

    # Left cutout: inner edge is at x = left_x + cutout_length/2
    left_cutout_raw = make_cutout(left_x, cy)
    # Select the two vertical edges on the inner (right) face of the left cutout
    left_cutout = (
        left_cutout_raw
        .faces(">X")
        .edges("|Z")
        .fillet(fillet_radius)
    )

    # Right cutout: inner edge is at x = right_x - cutout_length/2
    right_cutout_raw = make_cutout(right_x, cy)
    right

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00998088/gpt_generated.stl")