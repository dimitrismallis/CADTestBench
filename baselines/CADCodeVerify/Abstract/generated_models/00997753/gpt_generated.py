import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters
    outer_size = 100      # Outer square side length (mm)
    wall_thickness = 5    # Wall thickness (mm)
    height = 40           # Height of the mold (mm)
    corner_radius = 12    # Outer corner fillet radius (mm)
    inner_corner_radius = 8  # Inner cavity corner fillet (mm)
    through_hole_offset = 20 # Offset from outer size for through hole (mm)
    through_hole_radius = 6  # Corner radius for through hole (mm)

    # Outer square with rounded corners
    outer_sketch = (
        cq.Sketch()
        .rect(outer_size, outer_size)
        .vertices()
        .fillet(corner_radius)
    )

    # Extrude the outer profile
    mold = (
        cq.Workplane("XY")
        .placeSketch(outer_sketch)
        .extrude(height)
    )

    # Inner square (cavity) with rounded corners
    inner_size = outer_size - 2 * wall_thickness
    inner_sketch = (
        cq.Sketch()
        .rect(inner_size, inner_size)
        .vertices()
        .fillet(inner_corner_radius)
    )

    # Cut the cavity from the top face
    mold = (
        mold
        .faces(">Z").workplane()
        .placeSketch(inner_sketch)
        .extrude(-height)
    )

    # Through hole in the center, matching the outer profile but smaller
    through_hole_size = outer_size - through_hole_offset
    through_hole_sketch = (
        cq.Sketch()
        .rect(through_hole_size, through_hole_size)
        .vertices()
        .fillet(through_hole_radius)
    )

    # Cut the through hole from top to bottom, centered
    mold = (
        mold
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .placeSketch(through_hole_sketch)
        .extrude(-height, combine="cut")
    )

    return mold

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00997753/gpt_generated.stl')