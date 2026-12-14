import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        s = 60.0          # side length of equilateral triangle
        r = s / 3.0       # semicircle radius (diameter = 2/3 * s)
        h = s * math.sqrt(3) / 2  # height of equilateral triangle
    
        # Triangle vertices (pointing downward)
        # Top-left, Top-right, Bottom
        top_left  = (-s/2,  h/3)
        top_right = ( s/2,  h/3)
        bottom    = (  0, -2*h/3)
    
        # Unit vectors along the two sides from the bottom vertex
        # Side from bottom to top-left: direction (-1/2, sqrt(3)/2)
        # Side from bottom to top-right: direction (1/2, sqrt(3)/2)
        dx_l = (top_left[0]  - bottom[0]) / s  # = -0.5
        dy_l = (top_left[1]  - bottom[1]) / s  # = sqrt(3)/2
        dx_r = (top_right[0] - bottom[0]) / s  # = 0.5
        dy_r = (top_right[1] - bottom[1]) / s  # = sqrt(3)/2
    
        # Intersection points of semicircle with triangle sides
        # (at distance r from bottom vertex along each side)
        p_right = (bottom[0] + r * dx_r, bottom[1] + r * dy_r)
        p_left  = (bottom[0] + r * dx_l, bottom[1] + r * dy_l)
    
        # Midpoint of the arc (the point on the semicircle farthest from the chord)
        # The arc curves inward (upward into the triangle), so midpoint is at bottom + r*(0,1)
        # But wait - the center of the semicircle is at the bottom vertex
        # The arc from p_right to p_left going through the bottom vertex area
        # Since we're cutting out the corner, the arc curves toward the bottom vertex
        # Arc midpoint (lowest point of arc) = bottom vertex + r * (0, -1)? No...
    
        # Center of semicircle = bottom vertex
        # Arc goes from p_right to p_left
        # The arc that curves AWAY from triangle interior (downward) passes through (0, -2h/3 - r)
        # The arc that curves INTO triangle interior (upward) passes through (0, -2h/3 + r)
    
        # For a cutout at the bottom corner, we want the arc to curve INTO the triangle
        # (removing the corner material), so arc midpoint is at (0, -2h/3 + r)
        arc_mid = (0, bottom[1] + r)
    
        # Now build the profile using Sketch API
        # Path: top_left -> top_right (top edge)
        #       top_right -> p_right (right side, partial)
        #       arc from p_right through arc_mid to p_left (semicircle cutout)
        #       p_left -> top_left (left side, partial)
    
        sketch = (
            cq.Sketch()
            .segment(top_left, top_right)
            .segment(top_right, p_right)
            .arc(p_right, arc_mid, p_left)
            .segment(p_left, top_left)
            .assemble(tag="face")
        )
    
        result = cq.Workplane("XY").placeSketch(sketch).extrude(10)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00998714/gpt_generated.stl')
