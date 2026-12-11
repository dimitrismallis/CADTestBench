
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    base_len_x = 0.307377
    base_len_z = 0.307377
    base_extrude_y = 0.012295

    body_len_x = 0.307377
    body_len_z = 0.184426
    body_extrude_y = 0.737705

    # Create on the XZ plane, extruding along +Y
    base = (
        cq.Workplane("XZ")
        .rect(base_len_x, base_len_z)
        .extrude(base_extrude_y)
    )

    body = (
        cq.Workplane("XZ")
        .rect(body_len_x, body_len_z)
        .extrude(body_extrude_y)
    )

    final_result = base.union(body)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00522404/gpt_generated.stl")