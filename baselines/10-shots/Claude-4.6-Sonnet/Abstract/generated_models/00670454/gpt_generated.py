
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Page dimensions
    page_width = 80   # mm (X direction)
    page_height = 110  # mm (Y direction)
    page_thickness = 2  # mm (Z direction, small extrusion)

    # Hole parameters
    hole_diameter = 6   # mm
    hole_margin_x = 12  # mm from left edge to hole center
    hole_margin_y = 20  # mm from top/bottom edge to hole center

    # Create the rectangular page
    page = (
        cq.Workplane("XY")
        .rect(page_width, page_height)
        .extrude(page_thickness)
    )

    # The page is centered at origin, so:
    # Left edge is at x = -page_width/2
    # Bottom edge is at y = -page_height/2
    # Top edge is at y = +page_height/2

    hole_x = -page_width / 2 + hole_margin_x
    hole_y_bottom = -page_height / 2 + hole_margin_y
    hole_y_top = page_height / 2 - hole_margin_y

    # Add two punch holes on the left side (top and bottom)
    result = (
        page
        .faces(">Z").workplane()
        .pushPoints([
            (hole_x, hole_y_bottom),
            (hole_x, hole_y_top)
        ])
        .hole(hole_diameter)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00670454/gpt_generated.stl")