
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    height = 40.0          # trapezoid height in Y
    top_w = 60.0           # top width in X
    bottom_w = 100.0       # bottom width in X
    thickness = 20.0       # extrusion in Z

    wall = 8.0             # approximate wall thickness around the hole
    hole_top_w = top_w - 2 * wall
    hole_bottom_w = bottom_w - 2 * wall
    hole_height = height - 2 * wall

    # Safety checks to avoid invalid geometry
    if hole_top_w <= 0 or hole_bottom_w <= 0 or hole_height <= 0:
        raise ValueError("Hole dimensions became non-positive. Reduce 'wall' or increase outer dimensions.")

    def trapezoid_wire(wp: cq.Workplane, w_top: float, w_bottom: float, h: float) -> cq.Workplane:
        """
        Create a centered trapezoid (symmetric about Y axis) as a closed wire on the current workplane.
        Top edge at +h/2, bottom edge at -h/2.
        """
        y_top = h / 2.0
        y_bot = -h / 2.0
        return (
            wp
            .moveTo(-w_bottom / 2.0, y_bot)
            .lineTo(w_bottom / 2.0, y_bot)
            .lineTo(w_top / 2.0, y_top)
            .lineTo(-w_top / 2.0, y_top)
            .close()
        )

    # --- Outer solid ---
    outer = trapezoid_wire(cq.Workplane("XY"), top_w, bottom_w, height).extrude(thickness)

    # --- Inner trapezoidal hole (cut through all) ---
    final_result = (
        outer
        .faces(">Z").workplane()
        .add(trapezoid_wire(cq.Workplane("XY"), hole_top_w, hole_bottom_w, hole_height))
        .cutThruAll()
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00985482/gpt_generated.stl")