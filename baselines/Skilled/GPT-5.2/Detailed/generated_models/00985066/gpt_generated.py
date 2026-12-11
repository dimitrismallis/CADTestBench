
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions given in meters -> convert to mm (CadQuery default)
    m_to_mm = 1000.0

    # Plan (XY) dimensions
    col_len = 0.05 * m_to_mm          # column length along X
    col_w   = 0.35 * m_to_mm          # column width along Y (slightly larger than beam width)
    beam_len = 1.175 * m_to_mm        # horizontal section length along X
    beam_w   = 0.35 * m_to_mm         # horizontal section width along Y

    # Heights (Z)
    col_h  = 0.725 * m_to_mm          # column height
    beam_h = 0.025 * m_to_mm          # horizontal section height

    # Make columns slightly wider than the horizontal section (as requested)
    # Keep the horizontal section centered; columns centered on same Y.
    # If beam_w equals col_w from the prompt, we nudge beam_w down a bit.
    if beam_w >= col_w:
        beam_w = col_w - 5.0  # 5 mm narrower to ensure "slightly larger" columns

    # Derived placement: columns at the ends of the beam
    x_left_center  = -beam_len / 2.0 + col_len / 2.0
    x_right_center =  beam_len / 2.0 - col_len / 2.0

    # Build as union of 3 boxes:
    # - two tall columns
    # - one thin top beam (horizontal section) sitting on top of columns
    columns = (
        cq.Workplane("XY")
        .pushPoints([(x_left_center, 0.0), (x_right_center, 0.0)])
        .rect(col_len, col_w)
        .extrude(col_h)
    )

    beam = (
        cq.Workplane("XY", origin=(0, 0, col_h))
        .rect(beam_len, beam_w)
        .extrude(beam_h)
    )

    final_result = columns.union(beam)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00985066/gpt_generated.stl")