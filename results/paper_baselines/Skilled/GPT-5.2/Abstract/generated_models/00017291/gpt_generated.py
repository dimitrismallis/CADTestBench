
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    cube_size = 40.0                 # large cube edge length
    prism_scale = 0.25               # 1/4th the size (linear scale)
    prism_len = cube_size * prism_scale  # prism length (along X)
    tri_leg = cube_size * prism_scale    # right-triangle legs (in Y and Z)

    # --- Shape 1: Large cube (centered at origin) ---
    cube = cq.Workplane("XY").box(cube_size, cube_size, cube_size, centered=True)

    # --- Shape 2: Right triangular prism (1/4 size) ---
    # Build prism with its right-triangle cross-section in the YZ plane, extruded along +X.
    # Triangle vertices in (Y,Z): (0,0), (tri_leg,0), (0,tri_leg)
    prism = (
        cq.Workplane("YZ")
        .polyline([(0, 0), (tri_leg, 0), (0, tri_leg)])
        .close()
        .extrude(prism_len, both=False)  # extrude along +X from X=0 to X=prism_len
    )

    # Position prism so it touches the cube at the cube's +X face (x = cube_size/2),
    # and align two edges at the contact:
    # - Prism edge along X at (Y=0, Z=0) aligns with cube edge at intersection of +X, -Y, -Z.
    # - Prism edge along X at (Y=tri_leg, Z=0) aligns with cube edge at intersection of +X, +Y, -Z.
    #
    # Achieve this by translating prism so:
    #   X start (0) -> cube +X face: x = cube_size/2
    #   Y=0 -> cube -Y face: y = -cube_size/2
    #   Z=0 -> cube -Z face: z = -cube_size/2
    prism = prism.translate((cube_size / 2.0, -cube_size / 2.0, -cube_size / 2.0))

    # Return both shapes as a single Workplane (compound)
    final_result = cq.Workplane("XY").add(cube).add(prism)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00017291/gpt_generated.stl")