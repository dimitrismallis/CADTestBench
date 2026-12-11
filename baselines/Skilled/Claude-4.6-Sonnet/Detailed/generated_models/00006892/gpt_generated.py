
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    length = 1.5
    width = 0.52105
    height = 0.15789

    # Semi-circle diameter: half the length plus twice 0.067116
    semi_circle_diameter = length / 2 + 2 * 0.067116
    semi_circle_radius = semi_circle_diameter / 2

    # --- Base rectangular prism ---
    base = cq.Workplane("XY").box(length, width, height, centered=(True, True, True))

    # --- Semi-circle cutter ---
    # The semi-circle cuts through the center of one of the longer faces (the face along X, at +Y or -Y).
    # We position the semi-circle so its flat edge aligns with the longer face (at +Y edge of the prism).
    # The semi-circle extends inward (toward -Y) from that face.

    # The longer faces are parallel to XZ plane, at y = +width/2 and y = -width/2.
    # We cut from the +Y face inward.
    # The flat diameter of the semi-circle runs along X (length direction).
    # The curved part extends into the prism in the -Y direction.

    # Create the semi-circle profile on the XY plane:
    # Center the flat edge at (0, width/2) so it aligns with the +Y face.
    # The arc sweeps from (-radius, width/2) to (+radius, width/2) curving inward (toward -Y).

    flat_y = width / 2  # position of the flat edge (at the +Y face)

    cutter = (
        cq.Workplane("XY")
        .moveTo(-semi_circle_radius, flat_y)
        .lineTo(semi_circle_radius, flat_y)
        .threePointArc((0, flat_y - semi_circle_radius), (-semi_circle_radius, flat_y))
        .close()
        .extrude(height, both=True)
    )

    # --- Boolean cut ---
    result = base.cut(cutter)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00006892/gpt_generated.stl")