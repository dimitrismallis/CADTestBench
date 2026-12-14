
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    inner_diameter = 0.70248   # inches - hollow bore
    pipe_height = 0.75         # inches - total pipe height
    flange_outer_diameter = 0.825  # inches - flange outer diameter
    flange_height = 0.01125    # inches - thin flange thickness

    inner_radius = inner_diameter / 2
    flange_outer_radius = flange_outer_diameter / 2

    # Pipe wall outer radius - we need a wall thickness
    # The pipe body outer radius sits between inner and flange outer
    # Using flange outer as the pipe outer diameter for the main body
    pipe_outer_radius = flange_outer_radius  # 0.4125 inches

    # Build the hollow pipe (annular tube): outer circle minus inner bore
    # Extrude the annular cross-section for the full pipe height
    pipe = (
        cq.Workplane("XY")
        .circle(pipe_outer_radius)   # outer wall of pipe
        .circle(inner_radius)        # inner bore (subtracted)
        .extrude(pipe_height)
    )

    # Build the thin flange at the base (bottom face, z=0)
    # The flange extends beyond the pipe outer radius
    # Here flange_outer_diameter == pipe outer diameter, so the flange
    # is a solid disk at the base with the bore cut through it
    # To make a distinct flange ring, we add a solid annular disk at base
    # with a slightly larger outer radius concept:
    # Per the prompt: flange is formed by outer circle extrusion at base

    # Thin flange ring at the base: full disk minus bore, height = flange_height
    flange = (
        cq.Workplane("XY")
        .circle(flange_outer_radius)
        .circle(inner_radius)
        .extrude(flange_height)
    )

    # The flange is already part of the pipe base since they share the same radii.
    # To create a visible flange effect, we make the pipe body slightly thinner
    # and the flange at full outer diameter.

    # Redefine: pipe body has a thinner wall, flange has full outer diameter
    # Let pipe body outer radius be slightly less than flange
    pipe_body_outer_radius = inner_radius + (flange_outer_radius - inner_radius) * 0.5
    # ~(0.35124 + 0.06126) = 0.3556 inches outer radius for pipe body

    # Hollow pipe body (thinner wall, full height)
    pipe_body = (
        cq.Workplane("XY")
        .workplane(offset=flange_height)  # starts on top of flange
        .circle(pipe_body_outer_radius)
        .circle(inner_radius)
        .extrude(pipe_height - flange_height)
    )

    # Combine flange + pipe body
    result = flange.union(pipe_body)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00039012/gpt_generated.stl")