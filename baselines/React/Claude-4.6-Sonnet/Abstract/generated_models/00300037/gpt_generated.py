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
        # Parameters
        outer_w = 60.0      # total width of U
        outer_h = 50.0      # total height of U (in XY plane)
        wall_t = 10.0       # wall thickness of U arms and base
        extrude_h = 15.0    # extrusion height along Z
    
        # U-shape notch dimensions
        notch_w = outer_w - 2 * wall_t   # width of the notch (inner opening)
        notch_h = outer_h - wall_t       # height of the notch (from top)
    
        # Square dimensions for corner pieces
        sq_size = 15.0      # size of the squares
        overlap = 3.0       # how much they overlap with the U corners
    
        # Draw the U-shape as a closed polygon on XY plane
        # U-shape: outer rectangle with rectangular notch cut from top center
        # Corners of U (going around):
        # Bottom-left: (-outer_w/2, -outer_h/2)
        # Bottom-right: (outer_w/2, -outer_h/2)
        # Right arm top-right: (outer_w/2, outer_h/2)
        # Right arm top-left (inner): (outer_w/2 - wall_t, outer_h/2)
        # Inner right: (outer_w/2 - wall_t, -outer_h/2 + wall_t)
        # Inner left: (-(outer_w/2 - wall_t), -outer_h/2 + wall_t)
        # Left arm top-right (inner): (-(outer_w/2 - wall_t), outer_h/2)
        # Left arm top-left: (-outer_w/2, outer_h/2)
    
        hw = outer_w / 2
        hh = outer_h / 2
    
        u_points = [
            (-hw, -hh),                          # bottom-left
            (hw, -hh),                           # bottom-right
            (hw, hh),                            # top-right outer
            (hw - wall_t, hh),                   # top-right inner
            (hw - wall_t, -hh + wall_t),         # inner bottom-right
            (-(hw - wall_t), -hh + wall_t),      # inner bottom-left
            (-(hw - wall_t), hh),                # top-left inner
            (-hw, hh),                           # top-left outer
        ]
    
        # Create U-shape using polyline and close
        u_shape = (
            cq.Workplane("XY")
            .moveTo(*u_points[0])
            .polyline(u_points[1:])
            .close()
            .extrude(extrude_h)
        )
    
        # Square at bottom-left corner
        # The bottom-left corner of U is at (-hw, -hh)
        # Square should overlap by 'overlap' amount into the U
        # Square positioned so its top-right corner overlaps the U's bottom-left corner
        # Square center: (-hw - sq_size/2 + overlap, -hh - sq_size/2 + overlap)
        sq_left_cx = -hw - sq_size/2 + overlap
        sq_left_cy = -hh - sq_size/2 + overlap
    
        sq_left = (
            cq.Workplane("XY")
            .moveTo(sq_left_cx, sq_left_cy)
            .rect(sq_size, sq_size)
            .extrude(extrude_h)
        )
    
        # Square at bottom-right corner
        # The bottom-right corner of U is at (hw, -hh)
        # Square positioned so its top-left corner overlaps the U's bottom-right corner
        sq_right_cx = hw + sq_size/2 - overlap
        sq_right_cy = -hh - sq_size/2 + overlap
    
        sq_right = (
            cq.Workplane("XY")
            .moveTo(sq_right_cx, sq_right_cy)
            .rect(sq_size, sq_size)
            .extrude(extrude_h)
        )
    
        # Combine all three parts
        result = u_shape.union(sq_left).union(sq_right)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00300037/gpt_generated.stl')
