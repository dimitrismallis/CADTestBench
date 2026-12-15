
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (given as "units"; CadQuery uses mm by default, so we treat these as mm-equivalents)
    base_len = 0.75
    base_wid = 0.658737
    base_h   = 0.284211

    step_len = 0.347368
    step_wid = 0.658737
    step_h   = 0.135789

    # Extrusion thickness (the "width" of the pedestal in 3D)
    extrude_thickness = base_wid

    # Build a connected side profile in the XZ plane:
    # - Base rectangle: X in [0, base_len], Z in [0, base_h]
    # - Step rectangle on top: X in [0, step_len], Z in [base_h, base_h + step_h]
    profile = (
        cq.Workplane("XZ")
        .moveTo(0, 0)
        .lineTo(base_len, 0)
        .lineTo(base_len, base_h)
        .lineTo(step_len, base_h)
        .lineTo(step_len, base_h + step_h)
        .lineTo(0, base_h + step_h)
        .close()
    )

    # Extrude the profile symmetrically about the XZ plane to get total width = extrude_thickness
    final_result = profile.extrude(extrude_thickness, centered=True)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00671873/gpt_generated.stl")