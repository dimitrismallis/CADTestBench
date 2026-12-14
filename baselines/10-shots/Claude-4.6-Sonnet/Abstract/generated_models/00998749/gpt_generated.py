
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Dimensions ---
    base_width  = 120   # mm  (width)
    base_height = 60    # mm  (height, i.e. depth in Y; width = 2 × height)
    base_depth  = 4     # mm  extrusion depth of the base plate
    wall_thickness = 6  # mm
    wall_height    = 40 # mm  extrusion height of the walls

    inner_fillet = 3    # mm  fillet radius on inside corners of the wall profile

    # ------------------------------------------------------------------
    # 1.  BASE PLATE
    #     Rectangle 120 × 60, extruded 4 mm upward
    # ------------------------------------------------------------------
    base = (
        cq.Workplane("XY")
        .rect(base_width, base_height)
        .extrude(base_depth)
    )

    # ------------------------------------------------------------------
    # 2.  WALL PROFILE on the top face of the base
    #     Outer rectangle  = same footprint as the base (120 × 60)
    #     Inner rectangle  = shrunk by wall_thickness on every side
    #     The inner rectangle gets filleted corners so the inside of the
    #     box has a pleasant rounded feel.
    # ------------------------------------------------------------------
    inner_w = base_width  - 2 * wall_thickness   # 108 mm
    inner_h = base_height - 2 * wall_thickness   #  48 mm

    # Build the wall cross-section as a face with a hole.
    # We use a 2-D wire approach: outer rect minus inner rounded rect.
    outer_wire = cq.Wire.makeRect(base_width, base_height)

    # Inner rounded rectangle built from a CadQuery 2-D sketch
    inner_wire = (
        cq.Workplane("XY")
        .rect(inner_w, inner_h)
        .wires()
        .val()
    )

    # Fillet the inner wire corners
    # CadQuery doesn't expose 2-D wire filleting directly, so we build
    # the filleted inner profile by extruding a thin solid, filleting its
    # vertical edges, then taking the top face wire — but the simplest
    # reliable approach is to use a 3-D boolean:
    #
    #   wall solid = outer box  MINUS  inner filleted box
    #
    # This is clean and robust.

    outer_box = (
        cq.Workplane("XY")
        .workplane(offset=base_depth)          # sit on top of the base
        .rect(base_width, base_height)
        .extrude(wall_height)
    )

    inner_box = (
        cq.Workplane("XY")
        .workplane(offset=base_depth)
        .rect(inner_w, inner_h)
        .extrude(wall_height)
        # fillet all vertical (Z-direction) edges of the inner box
        .edges("|Z")
        .fillet(inner_fillet)
    )

    walls = outer_box.cut(inner_box)

    # ------------------------------------------------------------------
    # 3.  Combine base + walls
    # ------------------------------------------------------------------
    final_result = base.union(walls)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00998749/gpt_generated.stl")