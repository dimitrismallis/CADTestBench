import sys, os
import math
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters for the heart
    width = 40
    height = 36
    thickness = 8

    # Heart shape using arcs and lines for symmetry and classic look
    r = width * 0.25  # radius for the lobes
    lobe_center_y = height * 0.15
    top_y = height * 0.5
    bottom_y = -height * 0.5

    wp = (
        cq.Workplane("XY")
        # Start at bottom point
        .moveTo(0, bottom_y)
        # Left curve up to left lobe
        .threePointArc((-width * 0.5, lobe_center_y), (-width * 0.25, top_y))
        # Arc for left lobe
        .radiusArc((0, lobe_center_y + r), r)
        # Arc for right lobe
        .radiusArc((width * 0.25, top_y), r)
        # Right curve down to bottom
        .threePointArc((width * 0.5, lobe_center_y), (0, bottom_y))
        .close()
        .extrude(thickness)
    )
    return wp

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00857821/gpt_generated.stl')