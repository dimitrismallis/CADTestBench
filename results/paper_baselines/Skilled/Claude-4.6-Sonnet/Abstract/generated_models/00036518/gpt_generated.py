
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    radius = 20.0
    diameter = radius * 2
    height = diameter * 2  # height = twice the diameter = 80mm

    # --- Create the base cylinder ---
    cylinder = cq.Workplane("XY").cylinder(height, radius)

    # --- Create a cutting wedge that removes 1/3 of the material ---
    # The cut is made at an angle across the cylinder.
    # We want to remove 1/3 of the material with an angled slice.
    #
    # Strategy:
    # - The cylinder goes from z = -height/2 to z = +height/2 (centered)
    # - We create an angled cutting solid that:
    #     * At one side (x = -radius), cuts from z = 0 up to z = +height/2
    #     * At the other side (x = +radius), cuts from z = -height/6 up to z = +height/2
    #   This creates a diagonal slice that removes roughly 1/3 of the volume.
    #
    # More precisely: we define a tilted plane that intersects the cylinder
    # such that the cut removes 1/3 of the total volume.
    #
    # For a cylinder of height H and radius R, removing 1/3 means keeping 2/3.
    # We use a plane tilted along the X-axis.
    # The plane passes through z = z0 at x=0, tilted by angle theta.
    # The cut removes everything ABOVE the tilted plane.
    #
    # Volume above a tilted plane through a cylinder:
    # V_above = pi*R^2 * (H/2 - z0)  when the tilt is zero (horizontal cut at z0)
    # For a tilted cut, the average z of the cutting plane across the circle = z0.
    # So to remove 1/3: pi*R^2*(H/2 - z0) = (1/3)*pi*R^2*H
    # => H/2 - z0 = H/3  => z0 = H/2 - H/3 = H/6
    #
    # The tilt angle: we tilt the plane so it goes from z_top at x=-R to z_bot at x=+R
    # with average z0 = H/6. We choose a visually interesting tilt.
    # Let's tilt so the plane spans from z=0 at x=-R to z=H/3 at x=+R (avg = H/6). ✓

    z0 = height / 6.0   # average z of the cutting plane = H/6 above center
    # At x = -radius: z_plane = 0
    # At x = +radius: z_plane = height/3
    # Tilt angle about Y axis: tan(theta) = (height/3 - 0) / (2*radius)
    dz = height / 3.0
    dx = 2 * radius
    tilt_angle_deg = math.degrees(math.atan2(dz, dx))  # ~53.13° for our params

    # Build the cutting box: large enough to cover the cylinder,
    # then rotate it to create the angled cut.
    # The cutting solid removes everything above the tilted plane.
    #
    # We create a large box positioned above z=0 (in local coords),
    # then rotate it about the Y axis by tilt_angle, then translate to z0.

    cut_size = (radius + 10) * 3  # generous oversize

    # The cutting box in its local frame sits with its bottom face at z=0
    # and extends upward. After rotation about Y, the bottom face becomes the
    # angled cutting plane.
    cutter = (
        cq.Workplane("XY")
        .box(cut_size, cut_size, height * 2, centered=(True, True, False))
        # Rotate about Y axis to create the tilt
        .rotate((0, 0, 0), (

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00036518/gpt_generated.stl")