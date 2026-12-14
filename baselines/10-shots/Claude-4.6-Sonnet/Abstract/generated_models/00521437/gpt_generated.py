
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Base rectangle dimensions
    base_width = 120   # mm
    base_height = 10   # mm (width is ~12x height)
    base_depth = 3     # mm (slight extrusion)

    # Hole dimensions (slightly less than half the base width each)
    hole_width = 50    # mm (slightly less than base_width/2 = 60)
    hole_height = 6    # mm (slightly less than base_height = 10)
    hole_depth = base_depth  # through holes

    # Offset from center for symmetric placement
    # Each hole center is offset by ±(hole_width/2 + gap/2) from center
    gap_between = 8    # mm gap between the two holes
    hole_offset_x = (hole_width / 2) + (gap_between / 2)  # = 29 mm from center

    # Margin from edges: base_width/2 - hole_offset_x - hole_width/2
    # = 60 - 29 - 25 = 6 mm margin on outer edges (sufficient)

    # Create the base extruded rectangle
    result = (
        cq.Workplane("XY")
        .box(base_width, base_height, base_depth)
        # Work on the top face to cut holes
        .faces(">Z").workplane()
        # Left hole
        .center(-hole_offset_x, 0)
        .rect(hole_width, hole_height)
        .cutBlind(-base_depth)
        # Right hole
        .faces(">Z").workplane()
        .center(hole_offset_x, 0)
        .rect(hole_width, hole_height)
        .cutBlind(-base_depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00521437/gpt_generated.stl")