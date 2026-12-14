
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    thickness = 10.0  # extrusion thickness in +Z

    # "R" outline sizing
    stem_w = 12.0
    stem_h = 60.0

    bowl_outer_r = 18.0
    bowl_inner_r = 10.0

    # Positioning: stem at x in [0, stem_w], y in [0, stem_h]
    # Bowl centered to the right of the stem, near the top
    bowl_cx = stem_w + bowl_outer_r - 2.0
    bowl_cy = stem_h - bowl_outer_r

    # Diagonal leg
    leg_w = 12.0
    leg_h = 28.0
    leg_angle_deg = -35.0
    leg_anchor_x = stem_w * 0.55
    leg_anchor_y = stem_h * 0.45

    # --- Build 2D "R" profile on XY, then extrude ---
    wp = cq.Workplane("XY")

    # Stem rectangle
    stem = wp.rect(stem_w, stem_h, centered=False)

    # Outer bowl (add) and inner bowl (subtract) to form the counter
    outer_bowl = wp.center(bowl_cx, bowl_cy).circle(bowl_outer_r)
    inner_bowl = wp.center(bowl_cx, bowl_cy).circle(bowl_inner_r)

    # Diagonal leg: a rectangle rotated and positioned, then unioned
    leg = (
        wp.center(leg_anchor_x, leg_anchor_y)
        .transformed(rotate=(0, 0, leg_angle_deg))
        .rect(leg_w, leg_h, centered=True)
        .resetTransform()
    )

    # Combine into a single face: (stem + outer bowl + leg) - inner bowl
    profile = stem.union(outer_bowl).union(leg).cut(inner_bowl)

    # Extrude to 3D
    final_result = profile.extrude(thickness)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00520638/gpt_generated.stl")