
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    rect_width = 40.0       # width of the rectangle
    rect_height = 60.0      # height of the rectangle
    tag_thickness = 5.0     # extrusion thickness

    # The semi-circle radius equals half the rectangle width
    semi_radius = rect_width / 2.0  # 20.0

    # Hole diameter is 1/4th of the semi-circle diameter
    hole_diameter = (semi_radius * 2.0) / 4.0  # 10.0
    hole_radius = hole_diameter / 2.0           # 5.0

    # --- Build the U-shaped profile ---
    # The rectangle sits on top, the semi-circle is added at the bottom.
    # We'll draw the outline as a closed wire:
    #
    #   Top-left (-rect_width/2, rect_height)
    #   Top-right ( rect_width/2, rect_height)
    #   Bottom-right ( rect_width/2, 0)
    #   Semi-circle arc from (rect_width/2, 0) to (-rect_width/2, 0)
    #     passing through (0, -semi_radius)
    #   Back to Top-left
    #
    # The semi-circle center is at (0, 0), radius = semi_radius.

    half_w = rect_width / 2.0

    tag_profile = (
        cq.Workplane("XY")
        .moveTo(-half_w, rect_height)          # top-left
        .lineTo( half_w, rect_height)          # top-right
        .lineTo( half_w, 0.0)                  # bottom-right
        .threePointArc((0.0, -semi_radius), (-half_w, 0.0))  # semi-circle arc
        .close()                               # back to top-left
    )

    # Extrude the profile
    tag_solid = tag_profile.extrude(tag_thickness)

    # --- Circular cutout at the center of the semi-circle ---
    # The center of the semi-circle is at (0, 0) in XY.
    # We cut a cylinder of diameter = hole_diameter through the full thickness.
    tag_with_hole = (
        tag_solid
        .faces(">Z")
        .workplane()
        .moveTo(0.0, 0.0)
        .circle(hole_radius)
        .cutThruAll()
    )

    return tag_with_hole

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00031303/gpt_generated.stl")