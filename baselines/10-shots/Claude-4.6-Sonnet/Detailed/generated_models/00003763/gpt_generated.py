
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    cyl1_h = 0.248985
    cyl1_d = 0.192096
    cyl1_r = cyl1_d / 2

    cyl2_h = 0.220645
    cyl2_d = 0.13302
    cyl2_r = cyl2_d / 2

    cyl3_h = 0.070261
    cyl3_d = 0.250707
    cyl3_r = cyl3_d / 2

    total_h = 0.539891
    hole_d = 0.098666
    hole_r = hole_d / 2

    # Build the assembly from bottom to top:
    # cyl3 at bottom (z=0 to cyl3_h)
    # cyl2 on top of cyl3 (z=cyl3_h to cyl3_h+cyl2_h)
    # cyl1 on top of cyl2 (z=cyl3_h+cyl2_h to total_h)

    z0 = 0
    z1 = cyl3_h
    z2 = z1 + cyl2_h
    z3 = z2 + cyl1_h  # should equal total_h

    # Create cylinder 3 (bottom, largest diameter, shortest)
    cyl3 = (
        cq.Workplane("XY")
        .workplane(offset=z0)
        .circle(cyl3_r)
        .extrude(cyl3_h)
    )

    # Create cylinder 2 (middle)
    cyl2 = (
        cq.Workplane("XY")
        .workplane(offset=z1)
        .circle(cyl2_r)
        .extrude(cyl2_h)
    )

    # Create cylinder 1 (top)
    cyl1 = (
        cq.Workplane("XY")
        .workplane(offset=z2)
        .circle(cyl1_r)
        .extrude(cyl1_h)
    )

    # Union all three cylinders
    assembly = cyl3.union(cyl2).union(cyl1)

    # Create the central through-hole (cut through entire assembly)
    hole = (
        cq.Workplane("XY")
        .workplane(offset=z0)
        .circle(hole_r)
        .extrude(total_h)
    )

    result = assembly.cut(hole)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00003763/gpt_generated.stl")