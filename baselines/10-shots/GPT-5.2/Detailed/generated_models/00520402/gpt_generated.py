
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Units are assumed to be consistent (as given in the prompt)

    h = 0.75
    od = 0.078575
    id_ = 0.058318

    cut_d = 0.078654
    cut_r = cut_d / 2.0

    # --- Base hollow cylinder (axis along +Z, height = 0.75) ---
    tube = (
        cq.Workplane("XY")
        .circle(od / 2.0)
        .circle(id_ / 2.0)
        .extrude(h)
    )

    # --- Semi-circular cutter to remove material from the middle of the tube ---
    # We create a "half-cylinder" (a semicircle extruded) and subtract it.
    # Place it at mid-height of the tube and rotate it so the cut is oriented sideways.
    #
    # Semicircle is drawn on YZ plane so we can extrude along X, then rotate to taste.
    # The extrusion length is made larger than OD to guarantee a full cut through.
    cutter_len = od * 4.0  # generous length to pass through the tube

    # Build semicircle profile on YZ plane (Z is vertical in that sketch plane)
    semi_profile = (
        cq.Workplane("YZ")
        .moveTo(0, 0)
        .radiusArc((0, cut_r * 2.0), cut_r)   # arc from (0,0) to (0,2R) with radius R
        .lineTo(0, 0)
        .close()
    )

    half_cyl_cutter = (
        semi_profile
        .extrude(cutter_len / 2.0, both=True)  # symmetric extrusion about the sketch plane
    )

    # Position cutter at the middle of the tube in Z, then rotate for orientation.
    # - Translate to mid-height
    # - Rotate about Y so the extrusion direction aligns with X->(kept) and the semicircle faces the tube
    # - Rotate about Z to choose where around the tube the cut appears (0 deg = along +X direction)
    cutter = (
        half_cyl_cutter
        .translate((0, 0, h / 2.0))
        .rotate((0, 0, 0), (0, 1, 0), 90)   # orient the "half-cylinder" so it cuts laterally
        .rotate((0, 0, 0), (0, 0, 1), 0)    # adjust this angle if you want the cut around the circumference
    )

    result = tube.cut(cutter)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00520402/gpt_generated.stl")