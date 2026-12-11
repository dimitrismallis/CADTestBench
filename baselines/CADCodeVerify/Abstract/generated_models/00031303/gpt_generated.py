import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    rect_width = 40
    rect_height = 50
    semicircle_diameter = rect_width
    semicircle_radius = semicircle_diameter / 2
    tag_thickness = 4
    hole_diameter = semicircle_diameter / 4

    # --- Sketch U-shape: rectangle + semicircle at bottom ---
    s = (
        cq.Sketch()
        # Rectangle, bottom edge at y=0, top at y=rect_height
        .rect(rect_width, rect_height, angle=0)
        .moved(cq.Location(cq.Vector(0, rect_height/2, 0)))
        # Semicircle at bottom, center at (0,0)
        .segment((-semicircle_radius, 0), (semicircle_radius, 0))
        .arc((semicircle_radius, 0), (0, -semicircle_radius), (-semicircle_radius, 0))
        .assemble()
    )

    # --- Extrude the sketch ---
    tag = cq.Workplane("XY").placeSketch(s).extrude(tag_thickness)

    # --- Cut the circular hole at the center of the semicircle ---
    # The center of the semicircle is at (0, -semicircle_radius, *)
    tag = (
        tag
        .faces(">Z")
        .workplane(centerOption="ProjectedOrigin")
        .center(0, -rect_height/2 - semicircle_radius)
        .hole(hole_diameter, tag_thickness)
    )

    return tag

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00031303/gpt_generated.stl')