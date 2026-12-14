
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    length = 0.875
    width = 0.15
    height = 1.5
    fillet_r = 0.25
    hole_dia = 0.3
    hole_r = hole_dia / 2
    padding = -0.639071

    # Create the base rectangle sketch
    # We'll build the profile manually to fillet only two corners on the same long edge
    # The rectangle is in XY plane, length along X, width along Y
    # We want to fillet the two corners on one long edge (e.g., the top edge at y = width/2)
    
    # Half dimensions
    hx = length / 2
    hy = width / 2

    # Build the profile using a wire with selective fillets
    # Corners: BL(-hx,-hy), BR(hx,-hy), TR(hx,hy), TL(-hx,hy)
    # Fillet the two corners on the top edge: TR and TL
    # Since fillet_r = 0.25 > hy = 0.075, we need to be careful
    # Actually with fillet_r=0.25 and width=0.15, the fillet would exceed the geometry
    # Let's clamp fillet to a reasonable value: min(fillet_r, hy, hx)
    # But the prompt says 0.25 — let's use it and see; likely the shape becomes semicircular ends
    
    # Use the Sketch API to create the profile with selective vertex fillets
    # We'll place the rectangle and fillet only the top two vertices
    
    # Build profile manually:
    # Start at bottom-left, go clockwise, fillet top corners
    # Since fillet_r (0.25) > half-width (0.075), the top edge essentially becomes an arc
    # Clamp fillet to half the width to avoid degenerate geometry
    actual_fillet = min(fillet_r, hy, hx)
    # actual_fillet = 0.075 (hy is the limiting factor)
    
    # Create the 2D profile as a closed wire with fillets on top two corners
    # We'll use the Sketch API
    sketch = (
        cq.Sketch()
        .rect(length, width)
    )
    
    # We need to fillet only 2 corners (top edge corners)
    # Select vertices at top (max Y)
    # In Sketch API, we can select vertices by position
    # Use .vertices() with a filter — select vertices near y = +hy
    
    # Alternative: build the profile using Workplane wire operations
    # Let's use a direct wire approach for precise corner control
    
    # Build profile: rectangle with top two corners filleted
    # Points (before fillet): BL, BR, TR, TL going counter-clockwise
    # After fillet on TR and TL, the top corners become arcs
    
    r = actual_fillet  # effective fillet radius
    
    # Profile points for the wire (CCW):
    # Bottom edge: straight from BL to BR
    # Right edge: straight from BR to TR (with fillet at TR)
    # Top edge: arc at TR, straight across, arc at TL
    # Left edge: straight from TL to BL (with fillet at TL)
    
    profile = (
        cq.Workplane("XY")
        .moveTo(-hx, -hy)
        .lineTo(hx, -hy)
        .lineTo(hx, hy - r)
        .threePointArc((hx - r, hy), (hx - r * math.cos(math.pi/4), hy - r + r * math.sin(math.pi/4)))
    )
    
    # Actually, let's use a simpler approach with tangentArcPoint
    # Build the closed wire step by step
    
    profile = (
        cq.Workplane("XY")
        .moveTo(-hx, -hy)           # BL
        

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00986712/gpt_generated.stl")