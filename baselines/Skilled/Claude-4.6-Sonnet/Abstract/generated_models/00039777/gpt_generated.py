
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define a pentagon-like shape where the top-two edges are each
    # broken into two edges meeting at an obtuse angle very close to 180°.
    #
    # Standard regular pentagon vertices (pointing up), then we split
    # the top-left and top-right edges by inserting a midpoint that is
    # slightly "bumped" inward — creating an obtuse angle very close to 180°.

    # Regular pentagon: 5 vertices, flat bottom
    # Vertices ordered counter-clockwise starting from bottom-left
    R = 50.0  # circumradius
    # Angle offset so the pentagon has a flat bottom edge
    # For flat bottom: rotate so bottom edge is horizontal
    # Vertices at angles: 90+36, 90+36+72, ... (starting from top)
    # Let's place vertices with flat bottom:
    # bottom-left, bottom-right, right, top-right, top-left
    angles_deg = [90 + 36 + 72 * i for i in range(5)]
    # This gives: 126, 198, 270, 342, 54 degrees
    # Reorder to start from bottom-left going counter-clockwise:
    # Let's just compute all 5 and label them
    verts = []
    for a in angles_deg:
        rad = math.radians(a)
        verts.append((R * math.cos(rad), R * math.sin(rad)))

    # verts[0] = top-left      (126°)
    # verts[1] = left          (198°)
    # verts[2] = bottom        (270°) — actually bottom center
    # verts[3] = right         (342°)
    # verts[4] = top-right     (54°)
    #
    # The "top two edges" are:
    #   Edge A: verts[0] (top-left) -> verts[4] (top-right)  — this IS the top edge
    #   But a pentagon has 5 edges; the two upper-most edges are:
    #   Edge A: verts[4] (top-right) -> verts[0] (top-left)
    #   Which is just one edge (the top).
    #
    # Re-think: label clearly for a flat-bottom pentagon:
    #   P0 = bottom-left
    #   P1 = bottom-right
    #   P2 = right
    #   P3 = top  (apex)
    #   P4 = left
    # Edges: P0-P1 (bottom), P1-P2 (lower-right), P2-P3 (upper-right),
    #         P3-P4 (upper-left), P4-P0 (left)
    # The top TWO edges are: P2-P3 (upper-right) and P3-P4 (upper-left)

    # Recompute with flat bottom orientation:
    # flat bottom means one edge is horizontal at the bottom
    # Rotate so that the bottom edge is flat: offset angle by -90 + 36 = -54 deg
    offset = math.radians(270)  # pointing down for bottom vertex
    # Pentagon with one vertex pointing DOWN → flat top
    # Pentagon with one vertex pointing UP  → flat bottom
    # We want flat bottom → one vertex at bottom (270°)
    # Vertices at 270, 270+72=342, 270+144=54, 270+216=126, 270+288=198
    angles2 = [270 + 72 * i for i in range(5)]
    pts = []
    for a in angles2:
        rad = math.radians(a)
        pts.append((R * math.cos(rad), R * math.sin(rad)))

    # pts[0] = bottom (270°)
    # pts[1] = lower-right (342°)
    # pts[2] = upper-right (54°)
    # pts[3] = top / upper-left (126°)

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00039777/gpt_generated.stl")