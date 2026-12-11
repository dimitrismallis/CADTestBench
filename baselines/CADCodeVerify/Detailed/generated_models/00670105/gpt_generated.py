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
        # Dimensions
        rect_w = 0.477273
        rect_h = 0.2727275
        tri_base = 0.204545
        prism_width = 0.75
    
        # Let's assume the triangle sits on top of the rectangle, base centered.
        # We'll make the triangle isosceles, so its apex is centered above the rectangle.
        # Let's make the triangle height such that the two sides meet at the top.
        # For a triangle with base b and height h:
        # The triangle's vertices: left = (-b/2, 0), right = (b/2, 0), top = (0, h)
        # We'll place the rectangle's bottom at y=0, so its top is at y=rect_h.
        # The triangle's base is at y=rect_h, and its apex is at y=rect_h + tri_h.
    
        # Let's pick a reasonable triangle height, e.g., equal to the rectangle's height.
        tri_h = rect_h
    
        # Define the 5 points of the pentagon, starting from bottom left and going CCW:
        # 1. Bottom left of rectangle
        # 2. Bottom right of rectangle
        # 3. Top right of rectangle (right base of triangle)
        # 4. Apex of triangle
        # 5. Top left of rectangle (left base of triangle)
        # and back to 1.
    
        # Rectangle bottom left
        p1 = (-rect_w/2, 0)
        # Rectangle bottom right
        p2 = (rect_w/2, 0)
        # Rectangle top right (triangle base right)
        p3 = (tri_base/2, rect_h)
        # Triangle apex
        p4 = (0, rect_h + tri_h)
        # Rectangle top left (triangle base left)
        p5 = (-tri_base/2, rect_h)
    
        # Create the pentagonal profile
        pent_profile = (
            cq.Workplane("XY")
            .polyline([p1, p2, p3, p4, p5])
            .close()
            .extrude(prism_width)
        )
    
        return pent_profile
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00670105/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00670105/gpt_generated.step')
