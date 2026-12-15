
import cadquery as cq

Looking at this problem, I need to:

1. Create a rectangle (0.875 × 0.15) with two corners on one long edge filleted (radius 0.25)
2. Extrude to height 1.5 units
3. Add two circular holes (diameter 0.3) on the filleted side, positioned near the rounded corners

Let me analyze the geometry carefully. The rectangle is 0.875 long × 0.15 wide. The fillet radius is 0.25 on two corners of the same long edge. The holes have diameter 0.3 and are positioned with a padding of ~-0.639071 units.

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    length = 0.875
    width = 0.15
    height = 1.5
    fillet_r = 0.25
    hole_dia = 0.3
    hole_r = hole_dia / 2
    
    # The padding of -0.639071 suggests hole centers are placed relative to the rectangle edges
    # padding ~ -0.639071 applied to length and height dimensions
    # This likely means holes are offset inward from the corners
    
    # Create the base rectangle profile in XY plane
    # Rectangle centered at origin: x from -length/2 to length/2, y from -width/2 to width/2
    # Fillet two corners on one long edge (e.g., the top edge at y = +width/2)
    
    # Build the profile as a 2D sketch with selective fillets
    # We'll use a polygon approach with vertices, then fillet specific corners
    
    # Vertices of rectangle (centered):
    # Bottom-left: (-length/2, -width/2)
    # Bottom-right: (length/2, -width/2)
    # Top-right: (length/2, width/2)
    # Top-left: (-length/2, width/2)
    
    # Fillet the two top corners (same long edge = top edge)
    
    half_l = length / 2  # 0.4375
    half_w = width / 2   # 0.075
    
    # Create profile using wire/polyline with fillets on top corners
    pts = [
        (-half_l, -half_w),
        (half_l, -half_w),
        (half_l, half_w),
        (-half_l, half_w),
    ]
    
    result = (
        cq.Workplane("XY")
        .sketch()
        .polygon(pts, mode='a')
        .vertices(">Y")
        .fillet(fillet_r)
        .finalize()
        .extrude(height)
    )
    
    # Now add holes on the top face (the face at z = height)
    # The filleted side is the top long edge (y = +width/2 side)
    # Holes are near the rounded corners, on the top face
    # padding = -0.639071 applied to length and height
    # hole x positions: ±(half_l + padding) = ±(0.4375 - 0.639071) = ±(-0.201571) -- doesn't make sense
    
    # Let's interpret: hole centers at x = ±(half_l + padding), z relative to height
    # Or the holes are on the side face (the long face at y = +width/2)
    # On that face, coordinates would be x (along length) and z (height)
    # hole x: ±(half_l + padding) where padding = -0.639071 -> ±(0.4375 - 0.639071) negative
    # Try: hole positions at x = half_l + padding = 0.4375 + (-0.639071) = -0.201571 and mirrored
    # Actually let's try holes at x = ±(half_l - |padding| + something)
    
    # Simpler: place holes symmetrically near the two rounded corners
    # Corner positions: (±half_l, half_w) -> on the side face at y=half

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00986712/gpt_generated.stl")