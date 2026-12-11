
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    base_length = 0.75      # Total length of the U-shape base
    u_width = 0.3           # Width of the U-shape (depth of the U arms)
    wall_thickness = 0.15   # Thickness of the U walls (base_length / 5)
    base_height = 0.15      # Height of the base extrusion
    arm_height = 0.45       # Total height of the arms
    cap_extra = 0.45        # How much wider the closing rectangle is than u_width
    cap_width = u_width + cap_extra  # Total width of the closing cap

    # The U-shape profile (viewed from top, extruded in Z):
    # The U consists of:
    #   - A horizontal base bar at the bottom
    #   - Two vertical arms going up on left and right
    # 
    # Coordinate system (2D sketch on XY plane):
    #   X: along the length (0 to base_length)
    #   Y: along the width/depth (0 to u_width)
    #
    # U-shape outer boundary:
    #   Bottom-left: (0, 0)
    #   Bottom-right: (base_length, 0)
    #   Right arm goes up: (base_length, u_width)
    #   Inner right corner: (base_length - wall_thickness, u_width)
    #   Inner right arm goes down to base: (base_length - wall_thickness, wall_thickness)
    #   Inner base goes left: (wall_thickness, wall_thickness)
    #   Inner left arm goes up: (wall_thickness, u_width)
    #   Top-left inner: (0, u_width)
    #   Back to start: (0, 0)

    # Build the U-shaped profile as a closed wire
    u_profile = (
        cq.Workplane("XY")
        .moveTo(0, 0)
        .lineTo(base_length, 0)
        .lineTo(base_length, u_width)
        .lineTo(base_length - wall_thickness, u_width)
        .lineTo(base_length - wall_thickness, wall_thickness)
        .lineTo(wall_thickness, wall_thickness)
        .lineTo(wall_thickness, u_width)
        .lineTo(0, u_width)
        .close()
    )

    # Extrude the U-shape base to base_height
    u_base = u_profile.extrude(base_height)

    # Now create the closing cap rectangle on top of the U arms
    # The cap is centered on the U's length and extends cap_width in Y
    # Cap dimensions:
    #   X: 0 to base_length (same as U)
    #   Y: -cap_extra/2 to u_width + cap_extra/2 (centered, wider than U)
    # But we place it at Z = base_height (on top of the base)
    # 
    # Actually, re-reading the prompt: the cap closes the "open part" of the U
    # The open part is the top (Y = u_width side), so the cap sits on top of the arms
    # and extends outward by cap_extra total (making it wider than u_width)

    cap_y_start = -cap_extra / 2
    cap_y_end = u_width + cap_extra / 2

    # Create the cap as a separate box and union it
    # Cap: full length (base_length), cap_width wide, arm_height - base_height tall
    # positioned at Z = base_height
    cap_height = arm_height - base_height

    cap = (
        cq.Workplane("XY")
        .workplane(offset=base_height)
        .moveTo(0, cap_y_start)
        .lineTo(base_length, cap_y_start)
        .lineTo(base_length, cap_y_end)
        .lineTo(0, cap_y_

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00034256/gpt_generated.stl")