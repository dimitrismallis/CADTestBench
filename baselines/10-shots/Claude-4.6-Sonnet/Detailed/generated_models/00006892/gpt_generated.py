
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    length = 1.5
    width = 0.52105
    height = 0.15789

    # Semi-circle diameter calculation
    # diameter = half the length + 2 * 0.067116
    # But the problem states diameter ≈ 1.701232
    # Let's verify: 1.5/2 + 2*0.067116 = 0.75 + 0.134232 = 0.884232 (not matching)
    # Using the stated value directly: diameter = 1.701232
    # Actually re-reading: "half the length plus twice 0.067116"
    # Perhaps it means: diameter = length/2 * 2 + 2*0.067116 = length + 2*0.067116
    # = 1.5 + 0.134232 = 1.634232 (still not matching)
    # Let's just use the stated diameter value
    diameter = 1.701232
    radius = diameter / 2.0

    # Create the rectangular prism centered at origin
    prism = (
        cq.Workplane("XY")
        .box(length, width, height)
    )

    # The semi-circle cuts through the center of one of the longer faces
    # The longer faces are the ones with length along X and height along Z
    # They are at y = +width/2 and y = -width/2
    # We'll cut from the face at y = +width/2 (front face)
    # The semi-circle is in the XZ plane, centered at the center of that face
    # Since the radius > width/2, it will cut through the prism

    # Create the semi-circle cutter:
    # The semi-circle lies in the XZ plane (or a plane parallel to it)
    # positioned at the center of the longer face (y = width/2)
    # The flat edge of the semi-circle is along the face, and the curved part cuts inward

    # We'll create a full cylinder and position it so only the half inside the prism cuts
    # Actually, let's create a proper semi-circle profile and extrude it

    # The semi-circle center is at the midpoint of the longer face
    # Face at y = +width/2, center at x=0, z=0
    # The semi-circle is in the XZ plane with flat side along the face (y = width/2)
    # and curves inward (toward -y direction)

    # Create the cutter as a cylinder (full circle) - since radius > width/2,
    # it will naturally cut through the prism when positioned at the face center
    # But we want a semi-circle cut, so we use a half-cylinder

    # Semi-circle profile in XZ plane:
    # Center at (0, width/2, 0), flat edge along x-axis at y=width/2
    # Curves into the prism (negative y direction)

    # Build the semi-circle cutter using a 2D profile on the XZ plane
    # We'll work on the YZ plane rotated, or use a direct approach

    # Create cutter: semi-cylinder
    # Profile: semi-circle in XZ plane, extruded along Y
    # The semi-circle has its diameter along X, centered at x=0
    # Flat side at y = width/2 (the face), curves toward y = width/2 - radius

    # Use the face workplane approach
    # Work on XZ plane at y = width/2, draw semi-circle, extrude inward

    # The semi-circle profile: center at origin of the face workplane
    # half-circle from -radius to +radius along X, curving in -Y direction

    # Let's create the cutter directly
    # Semi-circle in XZ plane: points from angle 180 to 360 (or 0 to 180 going inward)

    # Create a 2D wire for the semi-circle on the XZ plane
    # Then extrude it along Y through the full width

    # Using cadquery: work on the front face (y = +

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00006892/gpt_generated.stl")