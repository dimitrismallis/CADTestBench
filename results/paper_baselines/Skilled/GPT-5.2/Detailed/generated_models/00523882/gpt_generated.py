
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    # Trapezoid 1 (main)
    b1 = 1.11043     # base length
    t1 = 0.55953     # top length
    h1 = 0.625913    # height
    w1 = 1.0011      # extrusion width (along +Y)

    # Trapezoid 2 (attached)
    b2 = 1.27908
    t2 = 0.619642
    h2 = 0.75
    w2 = 0.201835

    # Helper: build a right trapezoid in the XZ plane, then extrude along +Y.
    # Right trapezoid: left side vertical, bottom on Z=0, top on Z=height.
    # Points (X,Z): (0,0) -> (base,0) -> (top, height) -> (0,height)
    def right_trap_prism(base_len, top_len, height, width_y) -> cq.Workplane:
        prof = (
            cq.Workplane("XZ")
            .moveTo(0, 0)
            .lineTo(base_len, 0)
            .lineTo(top_len, height)
            .lineTo(0, height)
            .close()
        )
        # Extrude symmetrically about Y=0 so later alignment is easier
        return prof.extrude(width_y, centered=True)

    # --- Create main prism ---
    main = right_trap_prism(b1, t1, h1, w1)

    # --- Create secondary prism ---
    sec = right_trap_prism(b2, t2, h2, w2)

    # --- Positioning / alignment ---
    # Attach the second trapezoid to the +X side of the first.
    # We'll:
    # 1) rotate the second slightly about Y (so its slanted face "leans" similarly),
    # 2) translate it so its left vertical face (x=0 in its local coords) sits on x=b1 of the main,
    # 3) align bottoms (z=0) and center in Y.
    #
    # Note: since both are extruded centered about Y=0, no Y translation is needed.
    rot_deg = -8.0  # small tweak to "align properly" (adjust if desired)

    sec_pos = (
        sec
        .rotate((0, 0, 0), (0, 1, 0), rot_deg)   # rotate about global Y axis
        .translate((b1, 0, 0))                   # bring its x=0 face to main's x=b1 side
    )

    # Union into final model
    final_result = main.union(sec_pos)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00523882/gpt_generated.stl")