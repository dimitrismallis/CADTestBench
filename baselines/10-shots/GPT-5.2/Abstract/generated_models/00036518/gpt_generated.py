
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    diameter = 30.0
    radius = diameter / 2.0
    height = 2.0 * diameter  # height is twice the diameter

    # Slice definition:
    # "slice in half at an angle and remove 1/3rd the material"
    # Interpreted as: remove a wedge-like portion bounded by two angled planes
    # that meet along the cylinder axis, spanning 120 degrees (1/3 of 360).
    remove_fraction = 1.0 / 3.0
    wedge_angle_deg = 360.0 * remove_fraction  # 120 degrees

    # Make the base cylinder (centered on origin, Z up)
    cyl = cq.Workplane("XY").circle(radius).extrude(height)

    # Create a large "wedge" solid to subtract:
    # - Start with a big box that covers the cylinder
    # - Cut it by two planes through the Z axis, rotated +/- wedge_angle/2 about Z
    # - Intersect with a bounding box to keep the wedge finite
    big = 10.0 * max(radius, height)
    wedge_base = cq.Workplane("XY").box(2 * big, 2 * big, height + 2 * big, centered=True)

    # Define two half-spaces using large cutting boxes rotated about Z.
    # Each cut keeps one side of a plane passing through the Z axis.
    # We build the wedge as the intersection of the two half-spaces.
    half_angle = wedge_angle_deg / 2.0

    # A "knife" box that acts like a half-space cutter when used with split/keepTop/keepBottom
    knife = cq.Workplane("XY").box(2 * big, 2 * big, height + 4 * big, centered=True)

    # First half-space: keep points with angle >= -half_angle (approx via rotated knife cut)
    # Second half-space: keep points with angle <= +half_angle
    # We approximate half-spaces by cutting the big block with rotated knives.
    # Use split with a plane-like face: create a thin box and use its face as splitting tool.
    thin = 0.5  # thin thickness to approximate a plane
    plane_tool = cq.Workplane("XY").box(2 * big, thin, height + 4 * big, centered=True)

    # Build wedge by intersecting two half-spaces
    # Half-space 1
    hs1_tool = plane_tool.rotate((0, 0, 0), (0, 0, 1), -half_angle)
    hs1 = wedge_base.split(hs1_tool, keepTop=True)

    # Half-space 2 (opposite side)
    hs2_tool = plane_tool.rotate((0, 0, 0), (0, 0, 1), +half_angle)
    wedge = hs1.split(hs2_tool, keepBottom=True)

    # Limit wedge to the cylinder's radial extent by intersecting with a slightly larger cylinder
    wedge = wedge.intersect(cq.Workplane("XY").circle(radius * 1.05).extrude(height))

    # Subtract the wedge from the cylinder (removes ~1/3 of material)
    result = cyl.cut(wedge)

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00036518/gpt_generated.stl")