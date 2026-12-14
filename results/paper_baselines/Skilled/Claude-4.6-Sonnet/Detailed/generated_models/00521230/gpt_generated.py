
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    cyl_diameter = 0.02262
    cyl_radius = cyl_diameter / 2
    cyl_height = 0.75

    hole_diameter = 0.015476
    hole_radius = hole_diameter / 2

    # Hole positions along the cylinder axis (Z axis, cylinder centered at origin)
    # Cylinder spans from -cyl_height/2 to +cyl_height/2 when centered
    # Or from 0 to cyl_height if not centered

    # Let's place the cylinder with bottom at Z=0, top at Z=cyl_height
    # "near the top": 0.004167 units from the top edge
    #   => Z position = cyl_height - 0.004167
    # "near the bottom" (two holes):
    #   one at 0.123228 units from the bottom edge => Z = 0.123228
    #   one at 0.06399 units from the bottom edge  => Z = 0.06399

    z_top_hole    = cyl_height - 0.004167   # near top
    z_bottom_hole1 = 0.123228               # near bottom, farther from center
    z_bottom_hole2 = 0.06399               # near bottom, closer to center (slightly)

    # --- Build the main cylinder ---
    # Cylinder centered at origin in XY, extending from 0 to cyl_height in Z
    cylinder = (
        cq.Workplane("XY")
        .cylinder(cyl_height, cyl_radius)
    )

    # The cylinder() method centers the cylinder at the workplane origin,
    # so it spans from -cyl_height/2 to +cyl_height/2 in Z.
    # Adjust hole Z positions accordingly (shift by -cyl_height/2):
    half_h = cyl_height / 2

    z_top_hole_centered    = z_top_hole    - half_h
    z_bottom_hole1_centered = z_bottom_hole1 - half_h
    z_bottom_hole2_centered = z_bottom_hole2 - half_h

    # --- Cut holes through the cylinder (holes go through X direction) ---
    # Each hole is a through-hole perpendicular to the cylinder axis

    # Top hole
    cylinder = (
        cylinder
        .faces("|Z")
        .workplane(centerOption="CenterOfMass")
        .center(0, z_top_hole_centered)
        .circle(hole_radius)
        .cutThruAll()
    )

    # Bottom hole 1 (farther from bottom center)
    cylinder = (
        cylinder
        .workplane(offset=0)
        .center(0, z_bottom_hole1_centered)
        .circle(hole_radius)
        .cutThruAll()
    )

    # Bottom hole 2 (closer to bottom center)
    cylinder = (
        cylinder
        .workplane(offset=0)
        .center(0, z_bottom_hole2_centered)
        .circle(hole_radius)
        .cutThruAll()
    )

    # --- Rotate and translate for proper orientation ---
    # Rotate 90 degrees about X axis so the cylinder lies along Y axis
    # Then translate to a convenient position
    final_result = (
        cylinder
        .rotate((0, 0, 0), (1, 0, 0), 90)
        .translate((0, 0, half_h))
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00521230/gpt_generated.stl")