import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters
    outer_radius = 30
    inner_radius = 25
    height = 40
    bottom_thickness = 2
    tiny_hole_radius = 2

    # Large hollow cylinder
    outer = cq.Workplane("XY").cylinder(height, outer_radius)
    inner = cq.Workplane("XY").cylinder(height, inner_radius)
    hollow_cylinder = outer.cut(inner)

    # Close the bottom with a disk
    bottom_disk = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .circle(inner_radius)
        .extrude(bottom_thickness)
    )

    # Union the bottom disk to the cylinder
    model = hollow_cylinder.union(bottom_disk)

    # Add a small circular hole at the center of the bottom cap
    model = (
        model
        .faces("<Z")  # Select the bottom face
        .workplane(centerOption="CenterOfBoundBox")
        .hole(2 * tiny_hole_radius, bottom_thickness + 0.1)
    )

    return model

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00522355/gpt_generated.stl')