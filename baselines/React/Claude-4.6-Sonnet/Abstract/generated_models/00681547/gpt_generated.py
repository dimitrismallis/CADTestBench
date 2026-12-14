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
        # Define the irregular hexagon dimensions
        width = 60      # total width of the base rectangle
        height = 40     # total height of the base rectangle
        cut = 12        # how much to cut from each top corner (both x and y)
        thickness = 5   # extrusion thickness (small amount)
    
        # Define the 6 vertices of the irregular hexagon
        # Starting from bottom-left, going clockwise:
        # Bottom-left corner
        # Bottom-right corner
        # Right side going up
        # Top-right corner cut (angled)
        # Top-left corner cut (angled)
        # Left side going up
    
        half_w = width / 2
        half_h = height / 2
    
        # Vertices (clockwise from bottom-left):
        pts = [
            (-half_w, -half_h),          # bottom-left
            ( half_w, -half_h),          # bottom-right
            ( half_w,  half_h - cut),    # right side, below top-right cut
            ( half_w - cut,  half_h),    # top-right cut point
            (-half_w + cut,  half_h),    # top-left cut point
            (-half_w,  half_h - cut),    # left side, below top-left cut
        ]
    
        # Build the profile using the Sketch API
        result = (
            cq.Workplane("XY")
            .sketch()
            .polygon(pts, mode="a")
            .finalize()
            .extrude(thickness)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00681547/gpt_generated.stl')
