
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    outer_radius = 50.0
    inner_radius = 35.0
    extrude_height = 20.0
    bottom_thickness = 3.0

    # Create the annulus (ring) on the XY plane and extrude it
    annulus = (
        cq.Workplane("XY")
        .circle(outer_radius)          # outer circle
        .circle(inner_radius)          # inner circle (creates a hole)
        .extrude(extrude_height)       # extrude upward to form a hollow cylinder
    )

    # Create a solid disk at the bottom to close the cylinder
    bottom_cap = (
        cq.Workplane("XY")
        .circle(outer_radius)          # solid circle matching the outer radius
        .extrude(bottom_thickness)     # thin extrusion downward... actually upward
    )

    # Place the bottom cap below z=0 so it closes the bottom of the annulus
    bottom_cap = (
        cq.Workplane("XY")
        .workplane(offset=-bottom_thickness)
        .circle(outer_radius)
        .extrude(bottom_thickness)
    )

    # Union the annulus with the bottom cap
    final_result = annulus.union(bottom_cap)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00520675/gpt_generated.stl")