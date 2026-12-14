import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Main rectangle dimensions
        W = 240.0       # width
        H = W / 2      # height = 120mm (width is twice height)
        depth = H / 4  # extrusion depth = 30mm
    
        # Hole dimensions
        hole_w = 5 * W / 12   # 100mm
        hole_h = 7 * H / 10   # 84mm
        corner_r = 8.0         # fillet radius for hole corners
    
        # Hole center x positions (symmetrical)
        outer_wall = W / 12   # ~20mm
        hole_cx = outer_wall + hole_w / 2  # distance from center = 5W/24 = 50mm
        left_cx = -hole_cx
        right_cx = hole_cx
    
        # Build profile using Sketch API
        # Strategy: outer rect, then subtract two rounded rectangles
        # Use push + rect + vertices fillet approach per hole
    
        # Create the rounded hole sketches separately and subtract
        # Actually, let's try building the whole thing with explicit wire paths
        # using the Workplane 2D drawing approach
    
        # Use Workplane to draw the profile as a wire
        # Outer rectangle with two rectangular cutouts with rounded corners
    
        # Let's try the Sketch approach more carefully:
        # 1. Draw outer rect
        # 2. For each hole position, push location, draw rect, fillet vertices, subtract
    
        profile = (
            cq.Sketch()
            .rect(W, H)
            .push([(left_cx, 0)])
            .rect(hole_w, hole_h, mode="s")
            .reset()
            .push([(right_cx, 0)])
            .rect(hole_w, hole_h, mode="s")
            .reset()
        )
    
        # Now we need to fillet the hole corners
        # The outer rect vertices are at (±W/2, ±H/2)
        # Left hole vertices at (left_cx ± hole_w/2, ±hole_h/2)
        # Right hole vertices at (right_cx ± hole_w/2, ±hole_h/2)
        # We want to fillet only the hole vertices, not the outer corners
    
        # Let's try selecting vertices NOT at the outer corners
        # Outer corners are at x = ±W/2, y = ±H/2
        # We can select vertices that are NOT at the extremes of X and Y simultaneously
    
        # Try: select all vertices, then fillet - this will fillet everything including outer corners
        # That might actually look fine for a cinder block too, but let's try to be selective
    
        # Alternative: use NearestToPointSelector or coordinate-based filtering
        # Let's just fillet all vertices with a small radius for outer and larger for holes
        # Or: fillet all with corner_r - outer corners will also be rounded which is fine
    
        profile_with_fillets = (
            cq.Sketch()
            .rect(W, H)
            .push([(left_cx, 0)])
            .rect(hole_w, hole_h, mode="s")
            .reset()
            .push([(right_cx, 0)])
            .rect(hole_w, hole_h, mode="s")
            .reset()
            .vertices()
            .fillet(corner_r)
        )
    
        result = cq.Workplane("XY").placeSketch(profile_with_fillets).extrude(depth)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00997878/gpt_generated.stl')
