
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    # Top "desk" surface (octagon made from rectangle with corner cuts)
    top_len = 220.0   # X length
    top_wid = 120.0   # Y width
    corner_cut = 20.0 # size of right-angle triangle removed at each corner
    top_thk = 8.0     # small extrusion thickness

    # Hexagonal "legs" (columns) on opposite ends along X
    hex_flat_to_flat = 90.0  # across flats (distance between two parallel sides)
    leg_len = 70.0           # extrusion length outward from each end face

    # Derived: for a regular hexagon, across flats = sqrt(3) * R (R = circumradius)
    hex_R = hex_flat_to_flat / math.sqrt(3.0)

    # --- Build octagonal top surface ---
    # Start with rectangle, then cut 4 right triangles from corners
    top_profile = (
        cq.Workplane("XY")
        .rect(top_len, top_wid)
        # Cut triangles at each corner using a construction rectangle to locate vertices
        .rect(top_len, top_wid, forConstruction=True)
        .vertices()
        .polygon(3, corner_cut * math.sqrt(2.0))  # equilateral triangle; rotated to act as corner cut
        .rotate((0, 0, 0), (0, 0, 1), 45)         # make it a right-angle corner cut orientation
        .cutThruAll()  # cuts through the sketch region (2D boolean)
    )

    # CadQuery doesn't directly "cutThruAll" in 2D; instead, do 2D boolean by building wires:
    # We'll rebuild the octagon using a 2D face boolean approach.
    base_rect = cq.Workplane("XY").rect(top_len, top_wid).val()
    # Create 4 corner triangles positioned at rectangle corners and subtract them from the rectangle face
    tri_size = corner_cut
    # Right triangle points in local corner coordinates (right angle at the corner)
    tri_pts = [(0, 0), (tri_size, 0), (0, tri_size)]

    def corner_triangle_at(xc, yc, sx, sy):
        # sx, sy are +/-1 to mirror triangle into each corner
        pts = [(xc + sx * p[0], yc + sy * p[1]) for p in tri_pts]
        return cq.Face.makeFromWires(cq.Wire.makePolygon([(pts[0][0], pts[0][1], 0),
                                                         (pts[1][0], pts[1][1], 0),
                                                         (pts[2][0], pts[2][1], 0),
                                                         (pts[0][0], pts[0][1], 0)]))

    xh = top_len / 2.0
    yh = top_wid / 2.0
    # Corners: (+,+), (-,+), (-,-), (+,-)
    tri1 = corner_triangle_at(+xh, +yh, -1, -1)
    tri2 = corner_triangle_at(-xh, +yh, +1, -1)
    tri3 = corner_triangle_at(-xh, -yh, +1, +1)
    tri4 = corner_triangle_at(+xh, -yh, -1, +1)

    oct_face = base_rect.cut(tri1).cut(tri2).cut(tri3).cut(tri4)
    top_solid = cq.Workplane("XY").add(oct_face).extrude(top_thk)

    # --- Add two hexagonal columns on opposite ends (along X) ---
    # Place hexagons centered on the end faces, aligned with the surface ends.
    # Extrude outward: +X from the +X end face, and -X from the -X end face.
    # Use workplanes on the end faces to ensure perfect alignment.
    leg_pos = (
        top_solid
        .faces(">X").workplane(centerOption="CenterOfMass")
        .polygon(6, 2.0 * hex_R)  # polygon uses circumscribed diameter
        .extrude(leg_len)
        .faces("<X").workplane(centerOption="CenterOfMass")
        .polygon(6, 2.0 * hex_R)
        .extrude(leg_len)
    )

    final_result = leg_pos
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00998698/gpt_generated.stl")