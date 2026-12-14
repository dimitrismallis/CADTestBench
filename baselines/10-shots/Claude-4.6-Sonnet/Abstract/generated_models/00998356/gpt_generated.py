
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Isosceles triangle dimensions
    base_width = 80.0
    height = 100.0
    thickness = 10.0
    
    # Corner rounding radius for bottom corners
    fillet_radius = 8.0
    
    # Cut-off distance from apex (to create flat top edge)
    cutoff_height = 15.0  # how far down from apex the cut is made
    
    # Small hole radius
    hole_radius = 3.0
    hole_margin = 12.0  # distance from corner to hole center
    
    # Triangle vertices (centered on X, base at bottom)
    # Bottom-left, Bottom-right, Apex
    half_base = base_width / 2.0
    
    # Apex y position
    apex_y = height / 2.0
    base_y = -height / 2.0
    
    # The cut line y-position (cutting off the top corner)
    cut_y = apex_y - cutoff_height
    
    # Where the cut line intersects the triangle sides
    # Left side goes from (-half_base, base_y) to (0, apex_y)
    # Parametric: x = -half_base + half_base*t, y = base_y + height*t, t in [0,1]
    # At y = cut_y: t = (cut_y - base_y) / height
    t_cut = (cut_y - base_y) / height
    cut_x = half_base * t_cut  # right intersection x (positive)
    # Left intersection x is -cut_x
    
    # Build the profile using a polygon with rounded bottom corners
    # We'll use the Workplane 2D sketch approach with lines and arcs
    
    # Points for the truncated triangle (going counter-clockwise):
    # Bottom-left corner (will be filleted)
    # Bottom-right corner (will be filleted)
    # Top-right cut point
    # Top-left cut point
    
    bl = (-half_base, base_y)  # bottom-left
    br = (half_base, base_y)   # bottom-right
    tr = (cut_x, cut_y)        # top-right (cut)
    tl = (-cut_x, cut_y)       # top-left (cut)
    
    # Create the shape using offset/fillet approach:
    # Build as a wire with fillets on bottom corners
    
    result = (
        cq.Workplane("XY")
        .sketch()
        .polygon([bl, br, tr, tl], mode='a')
        .reset()
        .vertices("<Y")  # select bottom vertices
        .fillet(fillet_radius)
        .finalize()
        .extrude(thickness)
    )
    
    # Now add holes near each corner
    # Bottom-left hole
    bl_hole_x = -half_base + hole_margin
    bl_hole_y = base_y + hole_margin
    
    # Bottom-right hole
    br_hole_x = half_base - hole_margin
    br_hole_y = base_y + hole_margin
    
    # Top center hole (near the flat top edge, centered)
    top_hole_x = 0.0
    top_hole_y = cut_y - hole_margin * 0.8
    
    result = (
        result
        .faces(">Z").workplane()
        .pushPoints([(bl_hole_x, bl_hole_y), (br_hole_x, br_hole_y), (top_hole_x, top_hole_y)])
        .hole(hole_radius * 2)
    )
    
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00998356/gpt_generated.stl")