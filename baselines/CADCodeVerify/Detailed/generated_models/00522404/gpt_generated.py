import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    base_length = 0.307377
    base_width = 0.307377
    base_height = 0.012295

    pillar_length = 0.307377
    pillar_width = 0.307377 / 2  # exactly half the width of the base
    pillar_height = 0.737705

    # Create the base on the XZ plane (extrude along Y)
    base = (
        cq.Workplane("XZ")
        .center(0, 0)
        .rect(base_length, base_width)
        .extrude(base_height)
    )

    # Create the pillar body, centered and starting at the top of the base
    pillar = (
        cq.Workplane("XZ")
        .center(0, 0)
        .rect(pillar_length, pillar_width)
        .extrude(pillar_height)
        .translate((0, base_height, 0))
    )

    # Combine base and pillar
    result = base.union(pillar)
    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00522404/gpt_generated.stl')