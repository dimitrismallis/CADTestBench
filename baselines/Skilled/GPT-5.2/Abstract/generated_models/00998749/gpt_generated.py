
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    h = 40.0                 # rectangle "height" in XY
    w = 2.0 * h              # rectangle "width" is twice height
    base_thk = 3.0           # small depth for base
    wall_thk = 3.0           # wall thickness
    wall_h = 30.0            # wall height above base
    inside_fillet = 1.0      # rounded inside top edge (small)

    # --- Base: sketch rectangle and extrude ---
    base = cq.Workplane("XY").rect(w, h).extrude(base_thk)

    # --- Walls: two concentric rectangles on top face, extrude upward ---
    # Outer rectangle = outside of box
    # Inner rectangle = inside opening (offset inward by wall_thk)
    walls = (
        base.faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .rect(w, h)
        .rect(w - 2 * wall_thk, h - 2 * wall_thk)
        .extrude(wall_h)
    )

    # --- Add a small rounded edge for the inside corners/edges of the wall ---
    # Fillet the top inner edge loop (where the opening is) to soften inside corners.
    result = (
        walls.faces(">Z")
        .edges()
        .filter(lambda e: e.geomType() == "CIRCLE" or e.geomType() == "ELLIPSE")  # keep safe if any
    )
    # The above filter may select nothing; instead, fillet the inner rectangular top edges by selecting
    # the smaller wire on the top face and filleting its edges.
    try:
        from cadquery import selectors
        final_result = (
            walls.faces(">Z")
            .wires(selectors.AreaNthSelector(0))  # smallest wire = inner opening
            .edges()
            .fillet(inside_fillet)
        )
    except Exception:
        # Fallback: fillet all top edges lightly (still produces a reasonable result)
        final_result = walls.faces(">Z").edges().fillet(inside_fillet)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00998749/gpt_generated.stl")