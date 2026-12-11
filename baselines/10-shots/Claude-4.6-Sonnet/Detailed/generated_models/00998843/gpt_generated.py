
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    base_length = 0.5
    base_width = 0.75
    base_height = 0.15

    upper_length = 0.5
    upper_width = 0.35
    upper_height = 0.15

    hole_diameter = 0.2
    hole_radius = hole_diameter / 2

    total_height = base_height + upper_height  # 0.30

    # The upper block is positioned at one end of the base.
    # Base is centered at origin in X and Y by default with .box()
    # Base: X from -0.25 to 0.25, Y from -0.375 to 0.375, Z from -0.075 to 0.075
    # (if we center the whole thing at origin)

    # Let's build without centering first, then translate.

    # Base block centered at (0, 0, base_height/2)
    base = (
        cq.Workplane("XY")
        .box(base_length, base_width, base_height)
    )

    # Upper block: same length (0.5), reduced width (0.35), positioned at one end
    # "One end" means offset in Y direction
    # Base Y range: -0.375 to 0.375
    # Upper block width: 0.35, so Y range if at one end: 0.375 - 0.35 = 0.025 to 0.375
    # Center of upper block in Y: (0.025 + 0.375) / 2 = 0.2
    # Upper block Z center: base_height + upper_height/2 = 0.15 + 0.075 = 0.225

    upper_y_center = (base_width / 2) - (upper_width / 2)  # 0.375 - 0.175 = 0.2
    upper_z_center = base_height + upper_height / 2  # 0.225

    upper = (
        cq.Workplane("XY")
        .transformed(offset=cq.Vector(0, upper_y_center, upper_z_center))
        .box(upper_length, upper_width, upper_height)
    )

    # Combine base and upper
    result = base.union(upper)

    # The hole goes through the center of the upper block (in X and Y of upper block)
    # Hole center X: 0 (same as upper block center X)
    # Hole center Y: upper_y_center = 0.2
    # Hole passes through both blocks, so depth = total_height = 0.30
    # We drill from the top face of the upper block downward

    result = (
        result
        .faces(">Z").workplane()
        .center(0, upper_y_center)
        .hole(hole_diameter, total_height)
    )

    # Now adjust so the geometric center of the entire model aligns with origin
    # Current bounding box:
    # X: -0.25 to 0.25 -> center X = 0 ✓
    # Y: -0.375 to 0.375 -> center Y = 0 ✓
    # Z: 0 to 0.30 -> center Z = 0.15
    # Translate down by 0.15 in Z

    result = result.translate((0, 0, -total_height / 2))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00998843/gpt_generated.stl")