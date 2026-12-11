
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    circle_d = 0.358436
    circle_r = circle_d / 2.0

    stem_len = 0.192347                 # along X (to the right from circle edge)
    stem_w = 0.592709                   # along Y
    stem_h = 7.0 * stem_w               # along Y per prompt ("height" ~ 7x width)
    overlap = 0.02193                   # overlap into the circle from the tangency point

    hole_d = 0.052367
    hole_offset_from_top = 0.048552     # from the top edge of the rectangle (stem)

    extrude_depth = 0.029536

    # Layout:
    # - Put circle centered at origin.
    # - Attach a vertical "stem" rectangle to the right side of the circle.
    #   The stem's left edge is slightly inside the circle by `overlap`.
    # - Stem is centered in X about its own width, and in Y about 0,
    #   with its "top edge" at +stem_h/2.
    x_left = circle_r - overlap
    x_right = x_left + stem_w
    y_bottom = -stem_h / 2.0
    y_top = stem_h / 2.0

    # Hole position: centered in stem width (X), and offset down from top edge (Y)
    hole_x = (x_left + x_right) / 2.0
    hole_y = y_top - hole_offset_from_top

    # Create closed sketch area (circle + rectangle) and subtract hole, then extrude
    sketch = (
        cq.Workplane("XY")
        .circle(circle_r)
        .rect(stem_w, stem_h, centered=True)
        .translate((hole_x - 0.0, 0.0, 0.0))  # move the rectangle to desired X (we'll override below)
    )

    # The translate above doesn't place the rectangle correctly because the circle is at origin.
    # Build explicitly with two separate wires and union them in 2D:
    circle_wp = cq.Workplane("XY").circle(circle_r)
    stem_center_x = (x_left + x_right) / 2.0
    stem_center_y = 0.0
    stem_wp = cq.Workplane("XY").center(stem_center_x, stem_center_y).rect(stem_w, stem_h)

    profile = (
        cq.Workplane("XY")
        .add(circle_wp.val())
        .add(stem_wp.val())
        .combine()
        .center(hole_x, hole_y)
        .circle(hole_d / 2.0)
        .cutThruAll()  # will apply after extrusion if used; instead we'll do a 2D cut by using wire subtraction below
    )

    # Since cutThruAll needs a solid, do this: extrude union first, then cut the hole.
    solid = (
        cq.Workplane("XY")
        .add(circle_wp.val())
        .add(stem_wp.val())
        .combine()
        .extrude(extrude_depth)
    )

    final_result = (
        solid.faces(">Z")
        .workplane()
        .center(hole_x, hole_y)
        .hole(hole_d)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00998074/gpt_generated.stl")