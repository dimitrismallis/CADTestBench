
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    cyl_diameter = 40.0
    cyl_height = 30.0

    # Regular octagon "across flats" size (distance between two parallel sides)
    oct_across_flats = 16.0

    # --- Build cylinder ---
    result = (
        cq.Workplane("XY")
        .circle(cyl_diameter / 2.0)
        .extrude(cyl_height)
    )

    # For a regular n-gon, CadQuery's polygon(radius, n) uses the circumradius (to vertices).
    # Convert across-flats (2*apothem) to circumradius:
    # apothem = R * cos(pi/n)  => across_flats = 2*R*cos(pi/n) => R = across_flats/(2*cos(pi/n))
    n = 8
    oct_circumradius = oct_across_flats / (2.0 * math.cos(math.pi / n))

    # --- Cut octagonal through-hole from the top face ---
    result = (
        result
        .faces(">Z").workplane()
        .polygon(n, oct_circumradius)
        .cutThruAll()
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00997536/gpt_generated.stl")