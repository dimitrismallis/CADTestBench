import sys, os
import math
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    radius = 20
    height = 10
    trap_base = 8      # base of trapezium (on circle)
    trap_top = 4       # top of trapezium (inside circle)
    trap_height = 6    # height of trapezium (radially inward from edge)
    sector_angle = 30  # degrees, angle of the sector to remove for flat edge

    # 1. Create the main cylinder with a sector removed for a flat edge
    angle1 = 90 - sector_angle / 2
    angle2 = 90 + sector_angle / 2

    def polar(r, deg):
        rad = math.radians(deg)
        return (r * math.cos(rad), r * math.sin(rad))

    # Points for the sector cut (flat edge)
    p1 = polar(radius, angle1)
    p2 = polar(radius, angle2)

    # Sketch the circle with a sector removed (flat edge)
    wp = (
        cq.Workplane("XY")
        .moveTo(0, 0)
        .lineTo(*p1)
        .threePointArc(polar(radius, 90), p2)
        .lineTo(0, 0)
        .close()
        .extrude(height)
    )

    # 2. Add a small trapezoidal cutout at the top edge of the cylinder (on the flat edge)
    # Trapezoid centered on the flat edge
    flat_center = polar(radius * math.cos(math.radians(sector_angle / 2)), 90)
    flat_y = radius * math.sin(math.radians(sector_angle / 2))
    flat_x = 0

    # Trapezoid points (on the flat edge, at the very top face)
    trap_y = radius
    trap_x_left = -trap_base / 2
    trap_x_right = trap_base / 2
    trap_top_x_left = -trap_top / 2
    trap_top_x_right = trap_top / 2
    trap_top_y = radius - trap_height

    trap_pts = [
        (trap_x_left, trap_y),      # left base
        (trap_x_right, trap_y),     # right base
        (trap_top_x_right, trap_top_y),  # right top
        (trap_top_x_left, trap_top_y),   # left top
    ]

    # Cut the trapezoid from the top face (Z = height)
    wp = (
        wp.faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .polyline(trap_pts)
        .close()
        .cutBlind(-2)  # cut downward into the cylinder
    )

    return wp

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00681831/gpt_generated.stl')