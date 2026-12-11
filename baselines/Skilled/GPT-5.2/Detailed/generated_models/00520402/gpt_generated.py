
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    h = 0.75
    od = 0.078575
    id_ = 0.058318

    # Semi-circular cut diameter (slightly larger than OD per prompt)
    cut_d = 0.078654
    cut_r = cut_d / 2.0

    # --- Base: hollow cylinder (tube) along +Z ---
    tube = (
        cq.Workplane("XY")
        .circle(od / 2.0)
        .circle(id_ / 2.0)
        .extrude(h)
    )

    # --- Cut: semi-cylindrical "scoop" through the middle of the tube ---
    # We model the cutter as a half-cylinder extruded along X, then rotate/position it.
    # Create a half-disk profile on the YZ plane, extrude along X to span the tube.
    cut_len = od * 3.0  # ensure it fully passes through the part

    half_cyl_cutter = (
        cq.Workplane("YZ")
        # half-disk: keep y >= 0 half by intersecting with a rectangle
        .circle(cut_r)
        .intersect(cq.Workplane("YZ").rect(cut_d, cut_d / 2.0, centered=True).translate((0, cut_d / 4.0, 0)))
        .extrude(cut_len, both=True)
    )

    # Position cutter at mid-height of tube, and rotate about Z to set orientation.
    # - Translate in Z to the middle of the cylinder
    # - Translate in Y so the half-cylinder bites into the tube from the side
    # - Rotate around Z to change the "side" it cuts from (adjust angle as needed)
    cut_angle_deg = 90.0  # orientation around Z; change if needed
    cutter = (
        half_cyl_cutter
        .translate((0, 0, h / 2.0))
        .translate((0, od / 2.0, 0))  # bring cutter to the outer surface region
        .rotate((0, 0, 0), (0, 0, 1), cut_angle_deg)
    )

    final_result = tube.cut(cutter)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00520402/gpt_generated.stl")