
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Tag dimensions
    tag_width = 50
    tag_height = 80
    tag_thickness = 3
    corner_radius = 10

    # Hole dimensions
    hole_diameter = 6
    hole_offset_from_top = 10  # distance from top edge to hole center

    # Build the tag profile using a rounded rectangle (only top corners rounded)
    # We'll create a full rounded rect and then cut the bottom corners square
    # Actually, let's use a path approach: sketch the tag shape manually

    # Tag shape: rectangle with top two corners rounded
    # Bottom corners are square, top corners have radius = corner_radius
    half_w = tag_width / 2
    half_h = tag_height / 2

    # Build the 2D profile using polyline + arcs
    # Starting from bottom-left, going clockwise
    r = corner_radius

    tag = (
        cq.Workplane("XY")
        .moveTo(-half_w, -half_h)                          # bottom-left
        .lineTo(half_w, -half_h)                           # bottom-right
        .lineTo(half_w, half_h - r)                        # up to top-right arc start
        .threePointArc((half_w - r, half_h), (half_w - r, half_h))  # placeholder
        .close()
    )

    # Better approach: use a sketch with rounded top corners via offset or direct wire
    # Use cq.Workplane with a custom 2D wire

    # Let's build it with explicit line/arc segments
    half_w = tag_width / 2.0
    half_h = tag_height / 2.0
    r = corner_radius

    result = (
        cq.Workplane("XY")
        .moveTo(-half_w, -half_h)
        .lineTo( half_w, -half_h)
        .lineTo( half_w,  half_h - r)
        .threePointArc((half_w - r, half_h), (half_w - r - (r - r), half_h))
        .close()
    )

    # Cleanest approach: use a parametric sketch
    # Draw the outline manually with lines and arcs
    pts_and_arcs = (
        cq.Workplane("XY")
        .moveTo(-half_w, -half_h)                              # BL corner
        .lineTo( half_w, -half_h)                              # BR corner
        .lineTo( half_w,  half_h - r)                          # right side up
        .threePointArc(( half_w - r + r*math.cos(math.radians(45)),
                          half_h - r + r*math.sin(math.radians(45))),
                        ( half_w - r,  half_h))                # top-right arc
        .lineTo(-half_w + r,  half_h)                          # top edge
        .threePointArc((-half_w + r - r*math.cos(math.radians(45)),
                          half_h - r + r*math.sin(math.radians(45))),
                        (-half_w,  half_h - r))                # top-left arc
        .lineTo(-half_w, -half_h)                              # left side down
        .close()
        .extrude(tag_thickness)
    )

    # Add the circular hole near the top center
    hole_y = half_h - hole_offset_from_top

    final = (
        pts_and_arcs
        .faces(">Z").workplane()
        .moveTo(0, hole_y)
        .circle(hole_diameter / 2.0)
        .cutThruAll()
    )

    return final

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00670266/gpt_generated.stl")