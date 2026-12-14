
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Outer dimensions
    W = 120.0   # width of the outer rectangle
    H = 60.0    # height (W = 2*H)
    D = H / 4   # depth/extrusion = 15mm

    # Hole dimensions
    hole_w = W * 5 / 12   # ~50mm each
    hole_h = H * 7 / 10   # 42mm

    # Gap between the two holes and between holes and outer edges
    # Total width used by holes: 2 * hole_w = 2 * 50 = 100mm
    # Remaining width: 120 - 100 = 20mm split into 3 gaps (left, middle, right)
    gap = (W - 2 * hole_w) / 3  # ~6.67mm

    # Center X positions of the two holes
    # Left hole center: gap + hole_w/2
    # Right hole center: gap + hole_w + gap + hole_w/2
    left_cx  = -W/2 + gap + hole_w / 2
    right_cx =  W/2 - gap - hole_w / 2

    # Fillet radius for hole corners
    fillet_r = min(hole_w, hole_h) * 0.1  # 10% of smaller dimension

    result = (
        cq.Workplane("XY")
        .rect(W, H)
        .extrude(D)
    )

    # Cut left hole (rounded rectangle via slot/rect + fillet approach)
    # Use a 2D rounded rect by drawing rect and fileting in 2D
    # We'll use the cskHole approach: extrude a rounded rect and subtract

    def rounded_rect_wire(wp, cx, cy, w, h, r):
        """Add a rounded rectangle to the workplane at (cx, cy)."""
        return (
            wp.center(cx, cy)
            .rect(w, h)
        )

    # Build holes as solids and subtract
    left_hole = (
        cq.Workplane("XY")
        .center(left_cx, 0)
        .rect(hole_w, hole_h)
        .extrude(D)
    )
    # Fillet the vertical edges of the hole solid
    left_hole = left_hole.edges("|Z").fillet(fillet_r)

    right_hole = (
        cq.Workplane("XY")
        .center(right_cx, 0)
        .rect(hole_w, hole_h)
        .extrude(D)
    )
    right_hole = right_hole.edges("|Z").fillet(fillet_r)

    result = result.cut(left_hole).cut(right_hole)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00997878/gpt_generated.stl")