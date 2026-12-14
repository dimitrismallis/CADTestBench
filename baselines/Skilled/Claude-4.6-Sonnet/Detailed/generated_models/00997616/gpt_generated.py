
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    rect_width = 1.30586
    rect_height = 0.616516
    total_height = 1.25576
    tri_height = total_height - rect_height  # height of triangle on top
    corner_base = 0.019678
    corner_height = 0.101205
    extrude_depth = 0.023051

    # The pentagon shape is built as a closed wire in the XY plane.
    # We'll define the vertices of the shape:
    #
    # The rectangle spans from x = -rect_width/2 to x = rect_width/2
    # and from y = 0 to y = rect_height.
    # The triangle apex is at (0, total_height).
    # Corner cutouts remove small triangles from bottom-left and bottom-right.
    #
    # Bottom-left corner cutout:
    #   Original corner: (-rect_width/2, 0)
    #   Cut removes a triangle with base=corner_base along x and height=corner_height along y
    #   So instead of the corner, we go:
    #     (-rect_width/2 + corner_base, 0)  -> bottom edge start
    #     (-rect_width/2, corner_height)    -> left edge start
    #
    # Bottom-right corner cutout (mirror):
    #     (rect_width/2 - corner_base, 0)   -> bottom edge end
    #     (rect_width/2, corner_height)     -> right edge start

    hw = rect_width / 2.0

    # Define vertices going counter-clockwise (or clockwise) around the shape:
    # Start from bottom-left area, go clockwise:
    # 1. Bottom-left after cutout (on bottom edge)
    # 2. Bottom-right before cutout (on bottom edge)
    # 3. Bottom-right cutout point (on right edge)
    # 4. Top-right of rectangle
    # 5. Apex of triangle
    # 6. Top-left of rectangle
    # 7. Bottom-left cutout point (on left edge)
    # back to 1

    pts = [
        (-hw + corner_base, 0),           # 1: bottom-left, after corner cut
        (hw - corner_base, 0),            # 2: bottom-right, before corner cut
        (hw, corner_height),              # 3: bottom-right cutout point
        (hw, rect_height),                # 4: top-right of rectangle
        (0, total_height),                # 5: apex of triangle
        (-hw, rect_height),               # 6: top-left of rectangle
        (-hw, corner_height),             # 7: bottom-left cutout point
    ]

    # Build the 2D profile using the Sketch API
    # We'll use the Fluent API with lineTo calls
    sketch = (
        cq.Workplane("XY")
        .moveTo(pts[0][0], pts[0][1])
        .lineTo(pts[1][0], pts[1][1])
        .lineTo(pts[2][0], pts[2][1])
        .lineTo(pts[3][0], pts[3][1])
        .lineTo(pts[4][0], pts[4][1])
        .lineTo(pts[5][0], pts[5][1])
        .lineTo(pts[6][0], pts[6][1])
        .close()
    )

    # Extrude the sketch
    extruded = sketch.extrude(extrude_depth)

    # Rotate -90 degrees around Z-axis
    rotated = extruded.rotate((0, 0, 0), (0, 0, 1), -90)

    # Translate to position center at approximately (0.605354, -0.75, 0)
    # The bounding box center of the shape before translation:
    # x: 0 (symmetric), y: total_height/2, z: extr

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00997616/gpt_generated.stl")