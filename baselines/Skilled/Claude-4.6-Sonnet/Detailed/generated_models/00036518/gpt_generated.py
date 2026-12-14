
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    diameter = 0.375
    radius = diameter / 2
    height = 0.691189
    top_cut_length = 0.208765  # length along the top that remains after cut

    # Create the base cylinder
    cylinder = cq.Workplane("XY").cylinder(height, radius)

    # Define the cutting plane using 3 points that describe the angled slice.
    # The cut removes approximately one-third of the material.
    # The cutting plane:
    #   - Starts at the base of the cylinder on one side (x = -radius, z = -height/2)
    #   - Goes up to the top, leaving top_cut_length along the top
    #   - Angles down to the opposite side at the base (x = +radius, z = -height/2)
    #
    # We define the cut plane by three points:
    # P1: bottom of cylinder at x = -radius (one edge of the base)
    # P2: top of cylinder at x = -radius + top_cut_length (top edge after cut)
    # P3: bottom of cylinder at x = +radius (opposite edge of the base)
    #
    # The cutting plane passes through these three points.

    # Calculate the normal of the cutting plane
    # P1 at bottom-left, P2 at top (offset), P3 at bottom-right
    p1 = np.array([-radius, 0, -height / 2])
    p2 = np.array([-radius + top_cut_length, 0, height / 2])
    p3 = np.array([radius, 0, -height / 2])

    # Vectors in the plane
    v1 = p2 - p1
    v2 = p3 - p1

    # Normal vector (cross product)
    normal = np.cross(v1, v2)
    normal = normal / np.linalg.norm(normal)

    # The cutting plane passes through p1 with the computed normal
    # We'll use CadQuery's split functionality with a custom plane

    # Build the cutting plane origin (use p1 as the origin point on the plane)
    plane_origin = tuple(p1)
    plane_normal = tuple(normal)

    # Create the cutting plane
    cut_plane = cq.Plane(
        origin=cq.Vector(*plane_origin),
        normal=cq.Vector(*plane_normal)
    )

    # Use split to keep the "bottom" portion (the larger piece)
    # We need to determine which side to keep.
    # The normal points in a direction; keepBottom keeps the side opposite to normal.

    # Perform the split - keep the part on the side opposite to the normal direction
    # (which is the larger portion of the cylinder)
    result = (
        cq.Workplane(cut_plane)
        .add(cylinder)
    )

    # Alternative approach: use a large box as a cutter
    # Build a cutting box that removes the unwanted portion
    # The cutting box is defined to be on the "positive normal" side of the plane

    # Create a large cutting solid on the side we want to remove
    # We'll use the plane to split the cylinder
    sliced = cylinder.split(keepTop=False, keepBottom=True) if False else cylinder

    # Better approach: create an explicit cutting solid
    # The region to cut is above the angled plane
    # We create a large box and position/orient it to cut the right portion

    # Use the workplane-based split approach
    cut_wp = cq.Workplane(cut_plane)

    # Create a large rectangular cutter on the cut plane
    cutter_size = diameter * 10
    cutter = cut_wp.rect(cutter_size, cutter_size).extrude(height * 5)

    # Subtract the cutter from the cylinder
    sliced_cylinder = cylinder.cut(cutter)

    # Rotate the final object for proper orientation
    # Rotate 90 degrees around X axis to stand it upright, then adjust as needed
    final_result =

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00036518/gpt_generated.stl")