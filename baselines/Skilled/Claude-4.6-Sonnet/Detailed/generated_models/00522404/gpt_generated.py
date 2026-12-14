
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    base_length = 0.307377   # X dimension
    base_width  = 0.307377   # Z dimension
    base_extrude = 0.012295  # Y extrusion for base

    body_length = 0.307377   # X dimension (same as base)
    body_width  = 0.184426   # Z dimension (approx half of base_width)
    body_extrude = 0.737705  # Y extrusion for main body

    # --- Base: square on XZ plane, extruded along Y ---
    # Use the YZ plane so that the sketch is on XZ and extrusion goes along Y
    # Actually, use XZ plane: normal is Y, so extrude goes in +Y direction
    base = (
        cq.Workplane("XZ")
        .rect(base_length, base_width)
        .extrude(base_extrude)
    )

    # --- Body: smaller rectangle centered at same XZ location,
    #     extruded further along Y starting from the top of the base ---
    # The base occupies Y from -base_extrude/2 to +base_extrude/2
    # (extrude on XZ plane goes in +Y by default, centered=False by default for extrude)
    # Actually cq extrude goes in the workplane normal direction (+Y for XZ plane)
    # The base rect is centered at origin in XZ, extruded from Y=0 to Y=base_extrude

    # Move workplane to the top face of the base (at Y = base_extrude)
    body = (
        base
        .faces(">Y")
        .workplane()
        .rect(body_length, body_width)
        .extrude(body_extrude)
    )

    return body

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00522404/gpt_generated.stl")