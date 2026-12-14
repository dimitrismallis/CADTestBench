
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions
    length = 0.75      # X
    width  = 0.5       # Y
    height = 0.375     # Z

    semi_diam = 0.5357
    r = semi_diam / 2.0

    # --- Base rectangular solid: sketch rectangle then extrude ---
    base = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(height)
    )

    # --- Semi-circular cutout on one of the longer sides (X side) ---
    # Place the workplane on the +X side face.
    # On this face, the local 2D coordinates are:
    #   horizontal = Y, vertical = Z
    #
    # Draw a semicircle whose flat edge (diameter) lies on the face plane:
    #   - Use a D-shape profile: a full circle centered on the face, then trimmed by a vertical line
    #     at x=0 in the face workplane (which corresponds to the face plane itself).
    #   - The remaining half (x>=0) is the semicircle outside the face; extruding it negatively cuts inward.
    cut = (
        base
        .faces(">X").workplane(centerOption="CenterOfMass")
        .circle(r)
        .split(keepTop=True, keepBottom=True)  # no-op safety (doesn't harm if not supported)
    )

    # Create the D profile explicitly (robust approach)
    cut = (
        base
        .faces(">X").workplane(centerOption="CenterOfMass")
        .moveTo(0, 0)
        .circle(r)
        .split(keepTop=True, keepBottom=True)
    )

    # Instead of relying on split behavior differences, build the D profile with an explicit wire:
    # Circle centered at origin, then close with a line along the diameter at x=0 (in face coords).
    # The face plane is x=0; we keep the half with x>=0, so the flat edge lies on the face.
    d_profile = (
        cq.Workplane("YZ")  # same orientation as the +X face plane
        .circle(r)
        .faces()
    )

    # Build the cut directly on the +X face using a D-shaped sketch
    # In the +X face workplane, use (u=Y, v=Z). We'll create the semicircle wire by trimming a circle.
    wp = base.faces(">X").workplane(centerOption="CenterOfMass")

    # Use a 2D construction: circle + chord at u=0, then keep the right half (u>=0).
    # CadQuery doesn't have direct half-circle primitive; use three-point arc + line to form semicircle.
    semicircle_wire = (
        wp
        .moveTo(0, -r)                 # start at one end of diameter on the face
        .threePointArc((r, 0), (0, r))  # arc bulges outward from the face
        .lineTo(0, -r)                 # close along the diameter (flat edge on the face)
        .close()
    )

    # Cut into the part by extruding inward from the +X face.
    # Cut depth: go fully through the part (more than length).
    result = semicircle_wire.cutBlind(-length)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00995759/gpt_generated.stl")