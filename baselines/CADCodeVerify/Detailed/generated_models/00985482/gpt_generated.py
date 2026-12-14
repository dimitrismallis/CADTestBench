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
        # --- Parameters ---
        length = 0.75           # overall length (X)
        width = 0.340821        # overall width (Y)
        height = 0.031444       # extrusion height (Z)
        margin_right = 0.16366  # right margin (top base shorter by this much)
        margin_left = 0.117823  # left margin (top base shorter by this much)
        offset = 0.047166       # offset for inner trapezoidal hole
    
        # Calculate base widths
        base_bottom = length
        base_top = length - margin_left - margin_right
    
        # Outer trapezoid points (counterclockwise from bottom left)
        p0 = ( -base_bottom/2, -width/2 )  # bottom left
        p1 = (  base_bottom/2, -width/2 )  # bottom right
        p2 = (  base_bottom/2 - margin_right,  width/2 )  # top right
        p3 = ( -base_bottom/2 + margin_left,  width/2 )   # top left
    
        outer_pts = [p0, p1, p2, p3]
    
        # Create outer trapezoid solid
        wp = cq.Workplane("XY").polyline(outer_pts).close().extrude(height)
    
        # Calculate inner trapezoid points by offsetting each edge inward by 'offset'
        # Bottom edge
        inner_base_bottom = base_bottom - 2*offset
        inner_base_top = base_top - 2*offset
        inner_width = width - 2*offset
        inner_margin_right = margin_right * (inner_base_top / base_top) if base_top != 0 else 0
        inner_margin_left = margin_left * (inner_base_top / base_top) if base_top != 0 else 0
    
        # Inner trapezoid points (counterclockwise from bottom left)
        ip0 = ( -inner_base_bottom/2, -inner_width/2 )  # bottom left
        ip1 = (  inner_base_bottom/2, -inner_width/2 )  # bottom right
        ip2 = (  inner_base_bottom/2 - inner_margin_right,  inner_width/2 )  # top right
        ip3 = ( -inner_base_bottom/2 + inner_margin_left,  inner_width/2 )   # top left
    
        inner_pts = [ip0, ip1, ip2, ip3]
    
        # Cut the inner trapezoidal hole
        wp = wp.faces(">Z").workplane().polyline(inner_pts).close().cutBlind(-height)
    
        return wp
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00985482/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00985482/gpt_generated.step')
