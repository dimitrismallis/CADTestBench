
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    block_length = 0.5
    block_width = 0.5
    block_height = 0.633333

    cyl_height = 0.116667
    cyl_diameter = 0.316667
    cyl_radius = cyl_diameter / 2.0

    cavity_length = 0.411666
    cavity_width = 0.411666
    cavity_depth = 0.533333
    cavity_recess = 0.05  # bottom of cavity is recessed 0.05 from bottom of block

    # --- Build the rectangular block ---
    # Box centered at origin by default
    block = cq.Workplane("XY").box(block_length, block_width, block_height)

    # --- Add cylinder on top of the block ---
    # Top face of block is at Z = block_height / 2
    # Cylinder sits on top, so its base is at block_height/2 and top at block_height/2 + cyl_height
    block_with_cyl = (
        block
        .faces(">Z")
        .workplane()
        .circle(cyl_radius)
        .extrude(cyl_height)
    )

    # --- Hollow out cavity from the bottom ---
    # The block is centered at Z=0, so bottom face is at Z = -block_height/2
    # Cavity recess: the bottom of the cavity is 0.05 above the bottom face of the block
    # So cavity starts at Z = -block_height/2 + cavity_recess (from bottom)
    # and extends upward by cavity_depth
    # We cut from the bottom face upward:
    # The cavity bottom is at Z = -block_height/2 + cavity_recess
    # The cavity top is at Z = -block_height/2 + cavity_recess + cavity_depth
    # We cut from the bottom face (Z = -block_height/2) going inward (upward)
    # depth of cut from bottom face = cavity_recess + cavity_depth
    # But we want the cavity floor to be at cavity_recess above the bottom,
    # so we cut a depth of cavity_depth starting at cavity_recess from the bottom.
    # 
    # Strategy: cut a box from the bottom face with depth = cavity_depth + cavity_recess,
    # then add back a thin floor of thickness cavity_recess.
    # 
    # Simpler approach: 
    # Cut from bottom face going up by (cavity_depth + cavity_recess),
    # but only remove material from cavity_recess to (cavity_recess + cavity_depth).
    # 
    # Easiest: place a cutting box whose top is at block_height/2 - cavity_recess from bottom
    # i.e., at Z = -block_height/2 + cavity_recess + cavity_depth
    # and whose bottom is at Z = -block_height/2 + cavity_recess
    # 
    # Use a workplane at the bottom face and cut upward:
    # cutBlind cuts downward into the solid from the workplane.
    # So we work from the bottom face (facing -Z), workplane there,
    # draw the cavity rect, and cut upward (which is cutBlind going into the solid).
    
    # The bottom face is at Z = -block_height/2
    # We want to cut from Z = -block_height/2 + cavity_recess up to 
    # Z = -block_height/2 + cavity_recess + cavity_depth
    # 
    # Use a box subtraction approach with explicit positioning:
    
    # Cavity center Z: midpoint between cavity floor and cavity top
    # cavity floor Z = -block_height/2 + cavity_recess
    # cavity top Z   = -block_height/2 + cavity_recess + cavity_depth
    # cavity center Z = -block_height/2 + cavity_recess + cavity_depth/2

    cavity_center_z = -block_height / 2.0

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00520726/gpt_generated.stl")