
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    length = 0.75
    width = 0.5
    height = 0.375
    semi_circle_diameter = 0.5357
    semi_circle_radius = semi_circle_diameter / 2

    # Create the base rectangular box
    base = (
        cq.Workplane("XY")
        .box(length, width, height)
    )

    # The longer sides are along the X-axis (length = 0.75)
    # We'll place the semi-circular cutout on one of the longer sides (front face at y = +width/2)
    # The flat edge of the semi-circle aligns with the rectangle's surface (y = +width/2)
    # The semi-circle extends inward (negative Y direction)

    # Work on the front face (>Y face) to sketch the semi-circle
    # The semi-circle center is at the midpoint of the long edge
    # Center of the face: x=0, z=0 (relative to face workplane)
    # The flat edge is at y = width/2, semi-circle opens inward

    # Create the semi-circle cutout
    # We'll sketch on the XZ plane at y = width/2 (front face)
    # Semi-circle: flat edge along Z, centered at x=0, z=0 (center of the face)
    # The semi-circle arc goes from one end to the other, curving inward

    # Use the front face workplane
    # On the front face (>Y), the local X is the global X, local Y is global Z
    # We need to create a semi-circle with flat edge on the face and cut inward

    result = (
        base
        .faces(">Y")
        .workplane()
        .transformed(offset=cq.Vector(0, 0, 0))
    )

    # Build the semi-circle profile as a 2D wire on the front face
    # The flat edge is along the face (at depth=0), semi-circle curves inward
    # In the face workplane: horizontal axis = global X, vertical axis = global Z
    # Semi-circle center at (0, 0) on the face workplane
    # Flat edge from (-radius, 0) to (+radius, 0) along horizontal
    # Arc curves in the +vertical direction (into the face = -Y global)

    # We'll use a path: line from -r to +r, then arc back
    # Then extrude negatively (into the box)

    cutout = (
        cq.Workplane("XY")
        .workplane(offset=width / 2)  # at y = width/2 (front face)
        .transformed(rotate=cq.Vector(90, 0, 0))  # rotate to face the Y direction
    )

    # Alternative approach: directly build the semi-circle on the front face and cut
    # Use a simpler method with 2D sketch

    # Create semi-circle wire on the front face
    # Points for the semi-circle (flat edge horizontal, arc going inward)
    r = semi_circle_radius

    # Build the semi-circle cutout using a swept profile
    # Sketch on the >Y face, then extrude inward (negative direction = into box)
    result = (
        base
        .faces(">Y")
        .workplane()
        # Draw semi-circle: flat edge along X-axis, arc curves upward in local coords
        # Local X = global X, Local Y = global Z
        # We want the flat edge at local Y=0 (on the face surface)
        # and the arc to curve in local Y+ direction
        # But we need to cut INTO the box, so extrude in -normal direction
        .center(0, 0)
        .moveTo(-r, 0)
        .threePointArc((0, r), (r, 0))
        .lineTo(-r, 0)
        .close()
        .cutBlind(-width)  # cut through the full width
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00995759/gpt_generated.stl")