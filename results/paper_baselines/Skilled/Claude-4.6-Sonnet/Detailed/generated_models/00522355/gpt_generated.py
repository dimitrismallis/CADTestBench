
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    height = 0.75
    outer_diameter = 0.533654
    outer_radius = outer_diameter / 2
    wall_thickness = 0.017308
    inner_radius = outer_radius - wall_thickness

    # Small hollow circle (recess) in the bottom center
    small_hole_diameter = 0.090144
    small_hole_radius = small_hole_diameter / 2
    small_hole_depth = 0.034616

    # Create the hollow cylinder (tube) extruded along Z
    # Start with the outer circle, subtract the inner circle to get a ring, then extrude
    hollow_cylinder = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .extrude(height)
    )

    # Cut the inner cylinder to make it hollow (open top, closed bottom)
    # The inner cut starts from the top and goes down (height - 0 = full height but leave bottom)
    # We want a closed bottom, so cut from the top face downward leaving the bottom wall
    hollow_cylinder = (
        hollow_cylinder
        .faces(">Z")
        .workplane()
        .circle(inner_radius)
        .cutBlind(height)  # cut all the way through from top, leaving solid bottom? 
        # Actually cutBlind cuts downward from the workplane
        # We want to leave the bottom closed, so cut depth = height (full) but that removes bottom too
        # Instead cut depth slightly less than height to keep bottom
    )

    # Rebuild more carefully:
    # 1. Solid outer cylinder
    # 2. Cut inner cylinder from top, leaving bottom wall (no bottom wall thickness specified,
    #    so we treat the bottom as a flat solid disk closing the cylinder)
    # The bottom is simply the remaining solid after cutting the inner tube from the top

    # Let's redo this cleanly
    result = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .extrude(height)
        # Cut inner hollow from the top face downward, full height = open bottom
        # But we want closed bottom, so cut depth = height (leaves zero bottom thickness)
        # Typically "closed bottom" means we don't cut all the way through
        # We'll cut inner from top leaving a thin bottom (use full height cut = open,
        # or leave some bottom). Since no bottom thickness is specified, we cut full height
        # but keep the bottom disk by cutting only the inner tube starting slightly above bottom.
        # The simplest interpretation: cut inner from top for the full height (tube open at top,
        # closed at bottom with zero thickness bottom = just the annular wall).
        # Re-reading: "create a circle at the bottom to close it off" suggests the bottom IS closed.
        # We'll cut inner from top with depth = height, which makes it open at top and bottom.
        # Then add a bottom disk. But easier: cut inner from top with depth < height.
        # No bottom thickness given, so we assume bottom is just the base face (infinitely thin).
        # Best approach: cut inner hole from top for full height, bottom face remains as geometry.
    )

    # Clean rebuild:
    # Hollow cylinder with closed bottom (bottom disk is part of the solid)
    # Cut inner from top face going down by 'height' — this cuts through entirely
    # To keep bottom closed, cut depth = height - epsilon (very small bottom wall)
    # Since no bottom thickness is specified, we use a negligible bottom (0 thickness conceptually)
    # Practical approach: cut inner tube leaving bottom face intact by cutting depth = height

    bottom_wall = 0.0  # conceptually zero, but we need some thickness for geometry
    # Use a very small bottom thickness to keep it manifold
    inner_cut_depth = height  # cut all the way — bottom face still exists as a face

    result = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .extrude(height)
    )

    # Cut inner cylinder from top (cutBlind cuts downward from current workplane)
    result

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00522355/gpt_generated.stl")