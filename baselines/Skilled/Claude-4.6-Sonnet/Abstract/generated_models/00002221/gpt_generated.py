
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    length = 80.0   # long dimension (shared edge length)
    width  = 30.0   # short dimension of each rectangle
    height = 3.0    # thin extrusion thickness ("marginal")

    # --- Floor piece: lies flat on the XY plane ---
    # Rectangle: length x width, extruded upward by height
    floor = (
        cq.Workplane("XY")
        .rect(length, width, centered=True)
        .extrude(height)
    )

    # The floor occupies:
    #   X: -length/2 to +length/2
    #   Y: -width/2  to +width/2
    #   Z: 0 to height

    # --- Wall piece: stands vertically, connected along the back edge of the floor ---
    # The shared elongated edge runs along X at Y = +width/2, Z = 0..height
    # The wall extends upward (in Z) from that edge.
    # We build the wall on the XZ plane, positioned so its bottom edge
    # aligns with the back edge of the floor.

    # Wall base workplane: XZ plane shifted to Y = +width/2
    # The wall rectangle: length (along X) x width (along Z), thickness height (along Y)
    # Wall extends from Y = width/2 to Y = width/2 + height (outward)
    # and from Z = 0 to Z = width (upward)

    wall = (
        cq.Workplane(cq.Plane(
            origin=(0, width / 2 + height / 2, width / 2),
            xDir=(1, 0, 0),
            normal=(0, 1, 0)   # wall normal points in Y direction
        ))
        .rect(length, width)
        .extrude(height, both=True)  # extrude symmetrically so center is at Y = width/2 + height/2
    )

    # Rebuild wall more explicitly:
    # Wall: a box of dimensions length x height x width
    #   centered in X at 0
    #   Y from width/2 to width/2 + height
    #   Z from 0 to width
    wall = (
        cq.Workplane("XY")
        .box(length, height, width, centered=(True, False, False))
        .translate((0, width / 2, 0))
    )

    # Combine floor and wall
    final_result = floor.union(wall)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00002221/gpt_generated.stl")