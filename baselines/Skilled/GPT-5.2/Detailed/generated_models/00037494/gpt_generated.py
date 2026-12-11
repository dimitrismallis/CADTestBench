
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    outer_w = 0.23077
    outer_h = 0.23077

    inside_padding = 0.023077
    inner_w = outer_w - 2 * inside_padding  # 0.184616 -> ~0.18462
    inner_h = outer_h - 2 * inside_padding

    length_y = 0.75

    # Build on the XZ plane so extrusion is along +Y by default
    outer = cq.Workplane("XZ").rect(outer_w, outer_h).extrude(length_y)

    # Cut the inner square by extruding negatively along Y (i.e., -Y direction)
    final_result = (
        outer
        .faces(">Y").workplane(centerOption="CenterOfMass")
        .rect(inner_w, inner_h)
        .cutBlind(-length_y)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00037494/gpt_generated.stl")