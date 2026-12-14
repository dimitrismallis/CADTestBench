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
        s = 0.929516  # side length
        h = s * math.sqrt(3) / 2  # triangle height = 0.804676
    
        # Semicircle diameter = 0.619677, radius = 0.309839
        r = 0.619677 / 2  # = 0.309839
    
        # Triangle vertices (pointing downward, centroid at origin)
        # Top-left, Top-right, Bottom (apex)
        top_left = (-s/2, h*2/3)
        top_right = (s/2, h*2/3)
        bottom = (0, -h/3)
    
        # The semicircle is at the bottom corner, centered at the bottom vertex
        # It cuts into the triangle (upward direction)
        # The semicircle intersects the two sides of the triangle at the bottom vertex
    
        # The two sides meeting at the bottom vertex go to top_left and top_right
        # Direction from bottom to top_left: angle = atan2(top_left[1]-bottom[1], top_left[0]-bottom[0])
        # Direction from bottom to top_right: angle = atan2(top_right[1]-bottom[1], top_right[0]-bottom[0])
    
        # For equilateral triangle pointing down, the two lower sides make 60° angles with horizontal
        # The semicircle arc starts on the left side and ends on the right side
    
        # Point on left side at distance r from bottom vertex:
        dx_l = top_left[0] - bottom[0]
        dy_l = top_left[1] - bottom[1]
        len_l = math.sqrt(dx_l**2 + dy_l**2)  # = s
        p_left = (bottom[0] + r * dx_l/len_l, bottom[1] + r * dy_l/len_l)
    
        # Point on right side at distance r from bottom vertex:
        dx_r = top_right[0] - bottom[0]
        dy_r = top_right[1] - bottom[1]
        len_r = math.sqrt(dx_r**2 + dy_r**2)  # = s
        p_right = (bottom[0] + r * dx_r/len_r, bottom[1] + r * dy_r/len_r)
    
        # The arc goes from p_left to p_right, centered at bottom vertex
        # Midpoint of arc (at the bottom, pointing away from triangle interior)
        # The arc should curve downward (away from triangle), so midpoint is at bottom + (0, -r)
        arc_mid = (bottom[0], bottom[1] - r)
    
        # Build the sketch using line segments and arc
        # Path: top_left -> top_right (top edge) -> p_right (right side) -> arc -> p_left (left side) -> top_left
    
        result = (
            cq.Workplane("XY")
            .moveTo(top_left[0], top_left[1])
            .lineTo(top_right[0], top_right[1])
            .lineTo(p_right[0], p_right[1])
            .threePointArc(arc_mid, p_left)
            .lineTo(top_left[0], top_left[1])
            .close()
            .extrude(0.3)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00998714/gpt_generated.stl')
