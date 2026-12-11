
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    side_length = 60.0          # Length of each side of the equilateral triangle
    extrude_depth = 10.0        # Extrusion depth

    # Semicircle diameter = 2/3 of side length
    semicircle_diameter = (2.0 / 3.0) * side_length
    semicircle_radius = semicircle_diameter / 2.0

    # --- Equilateral triangle geometry (pointing downward) ---
    # For a downward-pointing equilateral triangle:
    #   - Two top corners (upper-left and upper-right)
    #   - One bottom vertex (pointing down)
    #
    # Height of equilateral triangle
    h = (math.sqrt(3) / 2.0) * side_length

    # Center the triangle at origin
    # Top-left vertex
    top_left  = (-side_length / 2.0,  h / 3.0 * 2.0)   # 2/3 of height above centroid... 
    # Actually let's place centroid at origin:
    # centroid is at h/3 from base (top edge) and 2h/3 from apex (bottom vertex)
    # Top edge is at y = h * (2/3) - h = ... let me recalculate cleanly.
    #
    # Centroid at origin:
    #   Bottom apex:    (0,        -2h/3)
    #   Top-left:       (-s/2,      h/3)
    #   Top-right:      ( s/2,      h/3)

    apex_bottom = (0.0,              -2.0 * h / 3.0)
    top_left    = (-side_length / 2.0,  h / 3.0)
    top_right   = ( side_length / 2.0,  h / 3.0)

    # --- Build the sketch using CadQuery Sketch API ---
    # We'll draw the triangle as a closed wire, then subtract a semicircle at the bottom apex.

    sketch = (
        cq.Sketch()
        # Draw the triangle face
        .polygon([top_left, top_right, apex_bottom], mode="a")
        # Subtract a semicircle at the bottom apex
        # The semicircle is centered at the bottom apex, opening upward (into the triangle)
        .push([(apex_bottom[0], apex_bottom[1])])
        .circle(semicircle_radius, mode="s")
    )

    # --- Extrude ---
    final_result = (
        cq.Workplane("XY")
        .placeSketch(sketch)
        .extrude(extrude_depth)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00998714/gpt_generated.stl")