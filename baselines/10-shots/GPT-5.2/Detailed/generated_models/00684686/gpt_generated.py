
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Base plate dimensions
    base_len = 0.231564
    base_wid = 0.028954
    base_h   = 0.926255

    # Rectangular hole (cut) dimensions (as provided)
    cut_len = 0.12897
    cut_h   = 0.479215  # used as Y-size of the cut rectangle on the top face
    bottom_gap = 0.005463

    # Create base solid (centered about origin by default)
    part = cq.Workplane("XY").box(base_len, base_wid, base_h, centered=True)

    # Place the cut rectangle near the "bottom" edge in Y on the top face.
    # Top face workplane uses local X/Y aligned to global X/Y.
    # Bottom of the base in Y is at -base_wid/2; we want bottom of cut at (-base_wid/2 + bottom_gap).
    # So center Y of cut is: y0 + cut_h/2
    y_bottom_base = -base_wid / 2.0
    cut_center_y = (y_bottom_base + bottom_gap) + (cut_h / 2.0)

    # Cut through the full height (negative extrude from the top face into the body)
    part = (
        part
        .faces(">Z").workplane()
        .center(0.0, cut_center_y)
        .rect(cut_len, cut_h)
        .cutBlind(-base_h)
    )

    # Final translation
    part = part.translate((-0.050509, -0.014477, 0.286873))

    return part

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00684686/gpt_generated.stl")