import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Layer 1: Base rectangle extruded slightly
        base_width = 60    # X direction
        base_depth = 40    # Y direction
        base_height = 5    # Z extrusion
    
        # Layer 2: Second rectangle, narrower on left/right (smaller width)
        rect2_width = 48   # narrower in X
        rect2_depth = 40   # same depth
        rect2_height = 5
    
        # Layer 3: Inverted isosceles trapezoid (wider at top than bottom)
        # Bottom width slightly longer than rect2_width, top even wider
        trap_bottom_width = 52   # slightly longer than rect2_width (48)
        trap_top_width = 66      # wider at top (inverted trapezoid)
        trap_depth = 40
        trap_height = 8
    
        # Build Layer 1: Base rectangle
        result = (
            cq.Workplane("XY")
            .rect(base_width, base_depth)
            .extrude(base_height)
        )
    
        # Build Layer 2: Second rectangle on top of layer 1
        result = (
            result
            .faces(">Z")
            .workplane()
            .rect(rect2_width, rect2_depth)
            .extrude(rect2_height)
        )
    
        # Build Layer 3: Inverted isosceles trapezoid on top of layer 2
        # "Vertically opposite" means the trapezoid is flipped - wider at top, narrower at bottom
        # Bottom of trapezoid: trap_bottom_width, Top: trap_top_width
        # Create as a polygon with 4 vertices
        z_offset = base_height + rect2_height  # top of layer 2
    
        half_bottom = trap_bottom_width / 2
        half_top = trap_top_width / 2
        half_depth = trap_depth / 2
    
        # Trapezoid vertices (in XY plane at the top of layer 2):
        # Bottom edge (narrower): at y=0 in local workplane
        # Top edge (wider): at y=trap_height in local workplane
        # But we draw the profile in 2D and extrude
        # The trapezoid cross-section in X-Z plane would be:
        # We'll draw it in the XY workplane as a 2D shape
    
        # Vertices of the trapezoid (2D profile, centered at origin):
        # Bottom (narrower): (-half_bottom, -half_depth) to (half_bottom, -half_depth)
        # Top (wider): (-half_top, half_depth) to (half_top, half_depth)
        # Wait - the depth stays the same, only width changes
        # So the trapezoid shape is in the X direction only
    
        # Actually the trapezoid profile when viewed from front (XZ plane):
        # Bottom width = trap_bottom_width, Top width = trap_top_width
        # We extrude this in Y (depth direction)
        # 
        # Let's create the trapezoid as a 2D wire in XY and extrude in Z
        # The 2D shape (top view would be a rectangle, front view is trapezoid)
        # 
        # For a proper 3D trapezoid prism:
        # We need to draw the trapezoidal cross-section and extrude along depth
    
        # Draw trapezoid in XY plane (X=width, Y=height of trapezoid)
        # then the depth will be the extrusion in... 
        # Actually let's think differently:
        # The trapezoid is a prism: trapezoidal cross-section extruded along Y (depth)
    
        # Trapezoidal cross-section in XZ plane:
        # Bottom (at z=0 local): from -half_bottom to +half_bottom
        # Top (at z=trap_height local): from -half_top to +half_top
    
        # Create the trapezoid layer using a sketch on the top face of layer 2
        trap_pts = [
            (-half_bottom, -half_depth),
            ( half_bottom, -half_depth),
            ( half_top,     half_depth),
            (-half_top,     half_depth),
        ]
    
        # Use the top face of layer 2 as workplane, draw trapezoid profile
        # The trapezoid here is in XY (plan view) - but we want it to be 
        # wider in X at the top (in Z). 
        # 
        # So we need to draw the trapezoidal profile in the XZ or YZ plane
        # and sweep/extrude along Y.
        #
        # Better approach: use a loft between two rectangles at different heights
        # Bottom rectangle (at z = base_height + rect2_height): trap_bottom_width x trap_depth
        # Top rectangle (at z = base_height + rect2_height + trap_height): trap_top_width x trap_depth
    
        trap_z_bottom = base_height + rect2_height
        trap_z_top = trap_z_bottom + trap_height
    
        # Create the trapezoid layer using loft
        trap_layer = (
            cq.Workplane("XY", origin=(0, 0, trap_z_bottom))
            .rect(trap_bottom_width, trap_depth)
            .workplane(offset=trap_height)
            .rect(trap_top_width, trap_depth)
            .loft()
        )
    
        # Combine all layers
        final_result = result.union(trap_layer)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00009843/gpt_generated.stl')
