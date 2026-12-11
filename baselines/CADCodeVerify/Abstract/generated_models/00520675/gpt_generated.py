import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters for the annulus
    outer_radius = 40
    inner_radius = 25
    height = 20

    # Create the annulus by subtracting the inner circle from the outer
    annulus = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .circle(inner_radius)
        .extrude(height)
    )

    # Create a bottom cap by drawing a circle at the base (covering the entire bottom)
    bottom_cap = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .extrude(0.5)
    )

    # Fuse the cap to the bottom of the annulus
    result = annulus.union(bottom_cap)

    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00520675/gpt_generated.stl')