
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    # Octagonal "desk surface" made from a rectangle with corner right-triangle cutouts
    top_len = 220.0   # X length
    top_wid = 120.0   # Y width
    corner_cut = 20.0 # leg length of the right-angle triangle removed at each corner
    top_thk = 8.0     # thickness of the surface

    # Hexagonal legs/columns
    hex_flat_d = 90.0   # across flats (approx; CadQuery polygon uses circumscribed diameter)
    hex_height = 140.0  # column height (extruded downward)
    end_margin = 0.0    # keep 0 to "align perfectly" with each end

    # Convert across-flats to circumscribed diameter for a regular hexagon:
    # For a regular hexagon: across_flats = sqrt(3) * R, where R is circumradius.
    # CadQuery polygon(diameter=...) uses circumscribed circle diameter = 2R.
    hex_circ_d = 2.0 * (hex_flat_d / math.sqrt(3.0))

    # --- Build octagonal surface (rectangle minus 4 corner triangles) ---
    base = (
        cq.Workplane("XY")
        .rect(top_len, top_wid)
        # Cut out four right-angle triangles from corners
        .moveTo(top_len/2 - corner_cut,  top_wid/2).lineTo(top_len/2,  top_wid/2).lineTo(top_len/2,  top_wid/2 - corner_cut).close()
        .moveTo(-top_len/2 + corner_cut, top_wid/2).lineTo(-top_len/2, top_wid/2).lineTo(-top_len/2, top_wid/2 - corner_cut).close()
        .moveTo(-top_len/2 + corner_cut, -top_wid/2).lineTo(-top_len/2, -top_wid/2).lineTo(-top_len/2, -top_wid/2 + corner_cut).close()
        .moveTo(top_len/2 - corner_cut,  -top_wid/2).lineTo(top_len/2, -top_wid/2).lineTo(top_len/2, -top_wid/2 + corner_cut).close()
        .extrude(top_thk)
    )

    # --- Add two hexagonal columns on opposite ends (±X) of the surface ---
    # Place hexagon centers so their outermost vertex touches the end of the top surface.
    # For a regular hexagon, the maximum X extent equals the circumradius R = hex_circ_d/2.
    hex_R = hex_circ_d / 2.0
    x_pos = (top_len / 2.0) - end_margin - hex_R

    legs = (
        base
        .faces("<Z").workplane(centerOption="CenterOfMass")
        .pushPoints([( x_pos, 0.0), (-x_pos, 0.0)])
        .polygon(6, hex_circ_d)
        .extrude(-hex_height)  # extrude downward to look like legs under an inverted desk surface
    )

    final_result = legs
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00998698/gpt_generated.stl")