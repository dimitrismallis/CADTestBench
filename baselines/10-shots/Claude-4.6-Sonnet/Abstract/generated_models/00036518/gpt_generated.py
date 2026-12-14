
import cadquery as cq

Looking at this prompt, I need to:

1. Create a cylinder where height = 2 × diameter (so if radius = r, height = 4r)
2. Slice it at an angle that removes 1/3rd of the material

To remove exactly 1/3rd of the material with an angled cut, I'll use a cutting plane that passes through the cylinder. The cut goes from one side of the top face down to a point 1/3rd of the height on the opposite side — this creates an angled slice that removes 1/3rd of the volume.

The cutting plane passes through:
- One edge of the top (z = height)  
- The opposite edge at z = height/3 (since the average z of the cut = 2/3 × height, leaving 2/3 of material... let me think more carefully)

For a cylinder, a planar cut from z=h on one side to z=z₀ on the other removes a wedge. The removed volume = π r² × (h - z₀)/2. Setting this to 1/3 of total volume π r² h gives (h - z₀)/2 = h/3, so z₀ = h/3.

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define dimensions: height = 2 * diameter = 4 * radius
    radius = 20.0
    diameter = 2 * radius       # 40 mm
    height = 2 * diameter       # 80 mm

    # Create the base cylinder centered at origin in Z
    cylinder = (
        cq.Workplane("XY")
        .cylinder(height, radius)
    )

    # The angled cut removes 1/3 of the material.
    # For a planar cut across a cylinder, the removed wedge volume = π r² (h_top - h_bot) / 2
    # Setting removed volume = (1/3) * π r² * height:
    #   (h_top - h_bot) / 2 = height / 3
    # Cut goes from z = +height/2 (top) on one side to z = +height/2 - 2*height/3 = -height/6 on the other.
    # Cylinder is centered, so top = +height/2, bottom = -height/2.
    # Cut plane: from z = height/2 at x = -radius  to  z = height/2 - 2*height/3 = -height/6 at x = +radius

    z_high = height / 2          #  40 mm  (top of cylinder, at x = -radius)
    z_low  = height / 2 - (2 * height / 3)  # -height/6 ≈ -13.33 mm  (at x = +radius)

    # The cutting box must be large enough to cover the full cylinder cross-section.
    # We build a large box and tilt it so its bottom face aligns with our cut plane.
    # Normal of cut plane: the plane passes through (-r, 0, z_high) and (r, 0, z_low).
    # Slope in x: dz/dx = (z_low - z_high) / (2*radius)
    cut_dz = z_low - z_high                  # -2*height/3
    angle_rad = math.atan2(-cut_dz, 2 * radius)   # tilt angle (positive = tilting up toward -x)
    angle_deg = math.degrees(angle_rad)

    # Midpoint of the cut line (in XZ plane):
    mid_z = (z_high + z_low) / 2            # height/2 - height/3 = height/6

    # Create a large cutting box, pivot around the midpoint of the cut
    box_size = 3 * radius   # large enough to cover cylinder
    cutter = (
        cq.Workplane("XY")
        .transformed(offset=cq.Vector(0, 0, mid_z), rotate=cq.Vector(0, angle_deg, 0))
        .box(box_size * 

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00036518/gpt_generated.stl")