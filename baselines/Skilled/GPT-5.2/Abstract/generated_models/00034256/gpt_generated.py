
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    u_outer_w = 40.0     # overall outside width of the U
    u_outer_h = 30.0     # overall outside height of the U
    wall = 6.0           # U wall thickness
    close_bar_h = 10.0   # height of the closing rectangle (the "cap" across the open end)
    close_bar_w = 55.0   # width of the closing rectangle (wider than U width)
    thickness = 12.0     # extrusion thickness (Z)

    # Derived inner dimensions for the U void
    u_inner_w = u_outer_w - 2.0 * wall
    u_inner_h = u_outer_h - wall  # open at the top, so only bottom wall reduces height

    # Build a U-shaped sketch by subtracting an inner rectangle from an outer rectangle,
    # then "fill in the empty space of the U-shape" by adding a closing bar across the open end.
    # Finally, extrude to make a 3D clamping bracket-like solid.
    wp = cq.Workplane("XY")

    # Outer U boundary (centered)
    outer = wp.rect(u_outer_w, u_outer_h)

    # Inner cutout rectangle shifted upward so the top is open (classic U profile)
    # Inner rectangle center Y is raised by wall/2 so it touches the top edge of the outer rectangle.
    inner = (
        wp
        .center(0, wall / 2.0)
        .rect(u_inner_w, u_inner_h)
    )

    # Closing bar: a rectangle wider than the U, placed at the open/top end
    # Centered at y = +u_outer_h/2 + close_bar_h/2 so it sits on top of the U opening.
    close_bar = (
        wp
        .center(0, u_outer_h / 2.0 + close_bar_h / 2.0)
        .rect(close_bar_w, close_bar_h)
    )

    # Combine into one 2D profile: (outer - inner) + close_bar, then extrude
    profile = outer.extrude(0)  # create pending wire context (no-op solid) is not desired
    # Instead, use a single sketch chain with boolean in 2D via wires:
    result = (
        cq.Workplane("XY")
        .rect(u_outer_w, u_outer_h)
        .rect(u_inner_w, u_inner_h, forConstruction=False)  # will be used as a second wire
    )

    # The above creates two wires; we want to cut the inner from the outer.
    # Easiest robust approach: make outer solid then cut inner solid, then union the close bar.
    u_solid = (
        cq.Workplane("XY")
        .rect(u_outer_w, u_outer_h)
        .extrude(thickness)
        .cut(
            cq.Workplane("XY")
            .center(0, wall / 2.0)
            .rect(u_inner_w, u_inner_h)
            .extrude(thickness)
        )
    )

    close_solid = (
        cq.Workplane("XY")
        .center(0, u_outer_h / 2.0 + close_bar_h / 2.0)
        .rect(close_bar_w, close_bar_h)
        .extrude(thickness)
    )

    final_result = u_solid.union(close_solid)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00034256/gpt_generated.stl")