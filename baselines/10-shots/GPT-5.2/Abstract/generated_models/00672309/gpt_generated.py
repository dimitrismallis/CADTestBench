
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (mm)
    outer_r = 20.0
    height = 15.0

    hole_r = outer_r * 0.5  # about half the outer radius

    # Channel (square) parameters
    channel_side = 6.0
    # Place the square so it intersects the outer wall and cuts inward
    channel_center_x = outer_r - channel_side / 2.0  # right edge flush with OD at x=outer_r

    # Base cylinder
    solid = (
        cq.Workplane("XY")
        .circle(outer_r)
        .extrude(height)
    )

    # Through-hole (negative extrude from top face)
    solid = (
        solid
        .faces(">Z").workplane()
        .circle(hole_r)
        .cutBlind(-height)
    )

    # Square channel cut (negative extrude from top face)
    solid = (
        solid
        .faces(">Z").workplane()
        .center(channel_center_x, 0)
        .rect(channel_side, channel_side)
        .cutBlind(-height)
    )

    final_result = solid
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00672309/gpt_generated.stl")