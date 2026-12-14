
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    length = 80.0
    width  = 40.0
    height = 10.0
    fillet_r = 8.0
    hole_d = 6.0
    hole_depth = height  # through holes
    hole_offset_x = 15.0  # distance from each end along length
    hole_offset_y = 10.0  # distance from the rounded edge inward

    # --- Build the 2D profile using Sketch API ---
    # Rectangle corners (centered at origin):
    # Bottom-left: (-length/2, -width/2)
    # Bottom-right: ( length/2, -width/2)
    # Top-right:   ( length/2,  width/2)
    # Top-left:    (-length/2,  width/2)
    # We want to fillet the two corners on the TOP long edge:
    # top-left and top-right corners.

    half_l = length / 2
    half_w = width / 2

    # Draw the profile as a closed wire with fillets at top corners
    profile = (
        cq.Workplane("XY")
        .moveTo(-half_l, -half_w)           # bottom-left
        .lineTo( half_l, -half_w)           # bottom-right
        .lineTo( half_l,  half_w)           # top-right (corner to fillet)
        .lineTo(-half_l,  half_w)           # top-left  (corner to fillet)
        .close()
    )

    # Extrude the profile
    solid = profile.extrude(height)

    # Fillet only the two top vertical edges (the ones at the top long edge)
    # The top corners are at x=±half_l, y=+half_w
    # These vertical edges run from z=0 to z=height at those XY positions
    # Select edges that are vertical (|Z) and near the top-long-edge side (>Y)
    solid = (
        solid
        .edges("|Z")
        .edges(">Y")
        .fillet(fillet_r)
    )

    # --- Add two circular holes on the top face near the rounded corners ---
    # Holes are on the top face (>Z), positioned near the two rounded corners
    # hole_offset_x from each end, hole_offset_y from the top edge (>Y side)
    hole_positions = [
        (-half_l + hole_offset_x,  half_w - hole_offset_y),
        ( half_l - hole_offset_x,  half_w - hole_offset_y),
    ]

    solid = (
        solid
        .faces(">Z")
        .workplane()
        .pushPoints(hole_positions)
        .hole(hole_d, hole_depth)
    )

    return solid

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00986712/gpt_generated.stl")