
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    base_length = 1.19143
    tri_height = 0.85714
    extrude_height = 0.085714
    
    # Corner rounding
    inner_r = 0.094286
    outer_d = 0.214604
    outer_r = outer_d / 2  # ~0.107302
    
    # Small hole diameter
    hole_dia = 0.094286
    hole_r = hole_dia / 2
    
    # Triangle vertices (isosceles, base centered on X axis)
    half_base = base_length / 2  # ~0.595715
    
    # Bottom-left, bottom-right, top (apex)
    bl = (-half_base, 0.0)
    br = ( half_base, 0.0)
    top = (0.0, tri_height)
    
    # The top corner is "cut off" with a flat edge near the top
    # We'll create a trapezoid-like shape by truncating the apex
    # Determine where to cut: create a flat edge near the top
    # The cut is at some height below the apex
    cut_height_frac = 0.85  # cut near the top
    cut_y = tri_height * cut_height_frac
    
    # Find x positions at cut_y on the left and right sides of the triangle
    # Left side: from bl=(-half_base, 0) to top=(0, tri_height)
    # Parametric: x = -half_base + t*(half_base), y = t*tri_height
    # At y=cut_y: t = cut_y/tri_height
    t_cut = cut_y / tri_height
    cut_x = half_base * t_cut  # x offset from center
    cut_left  = (-cut_x, cut_y)
    cut_right = ( cut_x, cut_y)
    
    # Flat top edge width
    flat_top_width = cut_x * 2
    
    # --- Build the 2D profile using Sketch API ---
    # We'll build the trapezoidal outline with rounded bottom corners
    # and then extrude it
    
    # Bottom corners rounding: use fillet on the sketch
    # We'll draw the trapezoid outline and fillet the bottom corners
    
    # Points of the trapezoid (counter-clockwise):
    # bottom-left, bottom-right, top-right, top-left
    pts = [
        bl,          # bottom-left
        br,          # bottom-right
        cut_right,   # top-right (truncated)
        cut_left,    # top-left (truncated)
    ]
    
    # Build profile via Workplane 2D drawing
    profile = (
        cq.Workplane("XY")
        .moveTo(pts[0][0], pts[0][1])
        .lineTo(pts[1][0], pts[1][1])
        .lineTo(pts[2][0], pts[2][1])
        .lineTo(pts[3][0], pts[3][1])
        .close()
    )
    
    # Extrude the trapezoid
    solid = profile.extrude(extrude_height)
    
    # Fillet the bottom two edges (vertical edges at bottom corners)
    # The bottom corners are at z=0 plane edges
    # Fillet bottom edges (the two bottom vertical corners)
    solid = solid.edges("|Z").fillet(outer_r * 0.5)
    
    # --- Add circular holes near each corner ---
    # Hole positions: near each of the 4 corners of the trapezoid
    # Offset inward from each corner
    hole_offset = outer_r * 1.2
    
    hole_positions = [
        (bl[0] + hole_offset,    bl[1] + hole_offset),     # bottom-left
        (br[0] - hole_offset,    br[1] + hole

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00998356/gpt_generated.stl")