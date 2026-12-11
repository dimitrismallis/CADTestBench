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
        # U-shaped clamping bracket parameters
        # U-shape outer dimensions
        u_outer_width = 40.0    # outer width of U
        u_outer_height = 30.0   # height of U arms
        u_wall_thickness = 8.0  # thickness of U walls (sides and bottom)
    
        # Closing bar (wider than U)
        bar_width = 54.0        # wider than u_outer_width
        bar_height = 8.0        # height of the closing bar
    
        # Extrusion depth
        depth = 20.0
    
        # Inner cutout dimensions
        u_inner_width = u_outer_width - 2 * u_wall_thickness   # 24mm
        u_inner_height = u_outer_height - u_wall_thickness      # 22mm (cutout from top)
    
        # Build the 2D profile using the Sketch API
        # The profile consists of:
        # 1. The U-shape (outer rectangle minus inner top cutout)
        # 2. The closing bar on top (wider rectangle)
    
        # Let's define the profile using wire drawing
        # Origin at bottom-center of the U
    
        # Profile points (going around the outer boundary):
        # The full profile from bottom-left, going clockwise:
    
        # Bottom of U: from (-u_outer_width/2, 0) to (u_outer_width/2, 0)
        # Right arm outer: up to (u_outer_width/2, u_outer_height)
        # Right side of bar: to (bar_width/2, u_outer_height)
        # Top of bar: to (bar_width/2, u_outer_height + bar_height)
        # Left side of bar top: to (-bar_width/2, u_outer_height + bar_height)
        # Left side of bar: to (-bar_width/2, u_outer_height)
        # Left arm outer: down to (-u_outer_width/2, u_outer_height)
        # Then close back to start
    
        # Inner cutout (subtracted):
        # From (-u_inner_width/2, u_outer_height) down to (-u_inner_width/2, u_wall_thickness)
        # across to (u_inner_width/2, u_wall_thickness)
        # up to (u_inner_width/2, u_outer_height)
    
        # Use the Sketch API to create the profile
        # Outer profile as a face, then subtract inner cutout
    
        ow = u_outer_width / 2
        iw = u_inner_width / 2
        bw = bar_width / 2
    
        # Create the outer profile using a closed wire
        # Points for outer profile (counter-clockwise when viewed from front)
        outer_pts = [
            (-ow, 0),
            (ow, 0),
            (ow, u_outer_height),
            (bw, u_outer_height),
            (bw, u_outer_height + bar_height),
            (-bw, u_outer_height + bar_height),
            (-bw, u_outer_height),
            (-ow, u_outer_height),
        ]
    
        # Inner cutout points (the hollow part of the U)
        inner_pts = [
            (-iw, u_wall_thickness),
            (iw, u_wall_thickness),
            (iw, u_outer_height),
            (-iw, u_outer_height),
        ]
    
        # Build using CadQuery Sketch
        sketch = (
            cq.Sketch()
            .polygon(outer_pts, mode="a")
            .polygon(inner_pts, mode="s")
        )
    
        result = (
            cq.Workplane("XY")
            .placeSketch(sketch)
            .extrude(depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00034256/gpt_generated.stl')
