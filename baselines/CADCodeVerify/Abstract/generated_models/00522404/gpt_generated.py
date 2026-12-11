import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    base_length = 20
    base_width = 20
    base_height = 5

    pillar_length = base_length
    pillar_width = base_width / 2  # narrower pillar
    pillar_height = 80

    # Create the base square on the XZ plane (CadQuery "YZ" plane)
    base = (
        cq.Workplane("YZ")
        .center(0, 0)
        .rect(base_length, base_width)
        .extrude(base_height)
    )

    # Create the tall, narrow pillar on top of the base, centered
    pillar = (
        cq.Workplane("YZ")
        .center(0, 0)
        .rect(pillar_length, pillar_width)
        .extrude(pillar_height)
        .translate((0, 0, base_height))  # move up so it sits on top of the base
    )

    # Combine base and pillar
    result = base.union(pillar)
    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00522404/gpt_generated.stl')