
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    length = 0.75
    width = 0.340821
    height = 0.031444
    right_margin = 0.16366
    left_margin = 0.117823
    hole_offset = 0.047166

    # --- Outer Trapezoid Vertices ---
    # The trapezoid is defined in the XY plane.
    # Bottom edge: full length along X
    # Top edge: inset by left_margin on the left and right_margin on the right
    #
    # Bottom-left:  (0, 0)
    # Bottom-right: (length, 0)
    # Top-right:    (length - right_margin, width)
    # Top-left:     (left_margin, width)

    outer_pts = [
        (0, 0),
        (length, 0),
        (length - right_margin, width),
        (left_margin, width),
    ]

    # --- Inner Trapezoid Vertices (hole) ---
    # Offset each edge inward by hole_offset.
    # We compute the inset trapezoid by moving each vertex inward
    # along the bisector of the two adjacent edges.

    def inset_trapezoid(pts, offset):
        """
        Compute an inset polygon by moving each vertex inward
        by the given offset along the interior bisector direction.
        """
        n = len(pts)
        inset = []
        for i in range(n):
            # Previous and next vertices
            prev_pt = np.array(pts[(i - 1) % n])
            curr_pt = np.array(pts[i])
            next_pt = np.array(pts[(i + 1) % n])

            # Edge vectors
            e1 = curr_pt - prev_pt
            e2 = next_pt - curr_pt

            # Inward normals (rotate edge vector 90° inward)
            # For a CCW polygon, inward normal is obtained by rotating edge 90° CW
            def inward_normal(e):
                length_e = np.linalg.norm(e)
                if length_e < 1e-12:
                    return np.array([0.0, 0.0])
                e_unit = e / length_e
                # Rotate 90° clockwise: (x, y) -> (y, -x)
                return np.array([e_unit[1], -e_unit[0]])

            n1 = inward_normal(e1)
            n2 = inward_normal(e2)

            # Bisector direction
            bisector = n1 + n2
            bisector_len = np.linalg.norm(bisector)
            if bisector_len < 1e-12:
                bisector = n1
                bisector_len = 1.0
            bisector = bisector / bisector_len

            # Scale offset by 1/sin(half_angle) to maintain uniform offset
            # sin(half_angle) = |bisector| / 2 before normalization
            # Actually use: offset_dist = offset / sin(angle_between_normals/2)
            # Simpler: use the formula offset / dot(bisector, n1)
            dot = np.dot(bisector, n1)
            if abs(dot) < 1e-12:
                dot = 1.0
            scale = offset / dot

            new_pt = curr_pt + bisector * scale
            inset.append(tuple(new_pt))
        return inset

    # Check winding order (should be CCW for inward normals to point inward)
    # Compute signed area
    def signed_area(pts):
        n = len(pts)
        area = 0.0
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            area += (x1 * y2 - x2 * y1)
        

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00985482/gpt_generated.stl")