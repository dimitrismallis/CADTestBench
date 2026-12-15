
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---

    # Unit conversion
    INCH = 25.4  # mm per inch

    # Given dimensions (inches -> mm)
    inner_d = 0.70248 * INCH
    pipe_h  = 0.75 * INCH

    flange_od = 0.825 * INCH
    flange_h  = 0.01125 * INCH

    inner_r = inner_d / 2.0
    flange_r = flange_od / 2.0

    # Build as two extrusions:
    # 1) Positive extrusion: inner circle up to full pipe height (acts as the main body)
    # 2) Negative extrusion: outer circle only at the base, cut away to leave a thin flange region
    #
    # Note: This interpretation creates a "pipe-like" ring at the base (flange) by removing
    # material outside the flange OD for only the flange thickness.
    pipe = cq.Workplane("XY").circle(inner_r).extrude(pipe_h)

    # Cut a shallow, larger-diameter pocket from the bottom to create the thin flange at the base
    flange_cut = cq.Workplane("XY").circle(flange_r).extrude(flange_h)
    result = pipe.cut(flange_cut)

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00039012/gpt_generated.stl")