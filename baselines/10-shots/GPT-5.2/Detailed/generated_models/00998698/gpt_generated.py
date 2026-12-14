
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Base rectangle dimensions
    rect_x = 0.5
    rect_y = 0.433013

    # Corner triangle cut size (chosen small to create an octagonal outline)
    tri_leg = 0.06

    # Base thickness
    base_thk = 0.125

    # Hex columns
    hex_diam = 0.5            # diameter across flats
    hex_flat_r = hex_diam / 2 # CadQuery polygon uses radius to vertices by default; we compute circumradius below
    hex_height = 0.75

    # Compute regular hexagon circumradius so that across-flats == hex_diam:
    # For a regular hexagon: across_flats = sqrt(3) * circumradius
    hex_circ_r = hex_diam / math.sqrt(3)

    # --- Build octagonal top surface from rectangle with corner triangle cuts ---
    base2d = cq.Workplane("XY").rect(rect_x, rect_y)

    # Cut small right triangles at each corner (axis-aligned), producing an octagon-like perimeter
    # Top-right
    base2d = (base2d
              .moveTo(rect_x/2 - tri_leg, rect_y/2)
              .lineTo(rect_x/2, rect_y/2)
              .lineTo(rect_x/2, rect_y/2 - tri_leg)
              .close()
              .cutThruAll())
    # Top-left
    base2d = (base2d
              .moveTo(-rect_x/2 + tri_leg, rect_y/2)
              .lineTo(-rect_x/2, rect_y/2)
              .lineTo(-rect_x/2, rect_y/2 - tri_leg)
              .close()
              .cutThruAll())
    # Bottom-left
    base2d = (base2d
              .moveTo(-rect_x/2 + tri_leg, -rect_y/2)
              .lineTo(-rect_x/2, -rect_y/2)
              .lineTo(-rect_x/2, -rect_y/2 + tri_leg)
              .close()
              .cutThruAll())
    # Bottom-right
    base2d = (base2d
              .moveTo(rect_x/2 - tri_leg, -rect_y/2)
              .lineTo(rect_x/2, -rect_y/2)
              .lineTo(rect_x/2, -rect_y/2 + tri_leg)
              .close()
              .cutThruAll())

    base3d = base2d.extrude(base_thk)

    # --- Add two hexagonal columns on opposite ends of the surface ---
    # Place them centered on the left/right ends along X, symmetric about origin.
    # Align to the midpoints of the base's left/right ends.
    x_off = rect_x / 2

    cols = (
        cq.Workplane("XY")
        .workplane(offset=base_thk)  # start on top of the base
        .pushPoints([(-x_off, 0.0), (x_off, 0.0)])
        .polygon(6, 2 * hex_circ_r)  # polygon takes diameter across vertices; 2*circumradius
        .extrude(hex_height)
    )

    final_result = base3d.union(cols)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00998698/gpt_generated.stl")