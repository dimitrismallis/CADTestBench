
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    t_h = 0.083333            # thickness of the horizontal section (web)
    t_leg = 0.416667          # thickness of each upright column (leg), twice the width requested
    leg_height = 0.475        # height of the inverted table (extrusion distance)
    hole_d = 0.1375           # hole diameter

    # Reasonable overall span for the "U" shape (not specified explicitly)
    # Outer width includes both legs and the inner opening.
    inner_gap = 1.0
    outer_w = inner_gap + 2.0 * t_leg
    outer_h = t_h + leg_height  # total 2D sketch height (top web + legs depth)

    # Build a U-shaped profile by subtracting an inner rectangle from an outer rectangle.
    # The resulting profile has:
    # - top web thickness = t_h
    # - side leg thickness = t_leg
    # - leg height below the web = leg_height
    u_profile = (
        cq.Workplane("XY")
        .rect(outer_w, outer_h)
        .rect(outer_w - 2.0 * t_leg, outer_h - t_h)  # inner void (open at bottom after subtraction)
        .extrude(1.0)  # temporary extrusion to enable a clean 3D boolean via cut; will re-extrude properly below
    )

    # Convert back to a face/profile by slicing, then extrude to the required leg height
    # (This approach keeps the profile construction robust.)
    u_face = u_profile.faces(">Z").workplane().split(keepTop=True).all()

    # Rebuild properly as a single solid by directly extruding the same 2D difference
    result = (
        cq.Workplane("XY")
        .rect(outer_w, outer_h)
        .rect(outer_w - 2.0 * t_leg, outer_h - t_h)
        .extrude(leg_height)  # creates the inverted-table body
    )

    # Hole at the center of the horizontal surface (the top web)
    result = (
        result
        .faces(">Z").workplane()
        .hole(hole_d)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00996001/gpt_generated.stl")