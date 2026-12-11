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
        u_length = 0.75          # width of U along X
        u_width = 0.199115       # depth of U along Y
        u_height = 0.165929      # extrusion height along Z
    
        sq_w = 0.126106          # square width (along X)
        sq_d = 0.225664          # square depth (along Y)
    
        # Wall thickness of U legs
        wall_t = sq_w  # 0.126106
        bottom_t = wall_t  # same as side wall thickness
    
        # U centered at origin
        # X: -u_length/2 to +u_length/2
        # Y: -u_width/2 to +u_width/2
    
        x0 = -u_length / 2        # -0.375
        x1 = x0 + wall_t          # -0.375 + 0.126106 = -0.248894
        x2 = -x1                  # +0.248894
        x3 = -x0                  # +0.375
    
        y0 = -u_width / 2         # -0.0995575
        y1 = y0 + bottom_t        # bottom inner edge
        y2 = -y0                  # +0.0995575 (top of U, open)
    
        # Draw U-shape as a closed wire (U opens upward in +Y)
        # Outer boundary with inner cutout forming the U
        u_shape = (
            cq.Workplane("XY")
            .moveTo(x0, y0)
            .lineTo(x3, y0)
            .lineTo(x3, y2)
            .lineTo(x2, y2)
            .lineTo(x2, y1)
            .lineTo(x1, y1)
            .lineTo(x1, y2)
            .lineTo(x0, y2)
            .close()
            .extrude(u_height)
        )
    
        # Two squares at bottom corners, slightly overlapping the U corners
        # Bottom-left corner of U is at (x0, y0)
        # Bottom-right corner of U is at (x3, y0)
    
        # Slight overlap amount
        overlap = 0.005
    
        # Left square: centered so it slightly overlaps the bottom-left corner
        # Square extends from (x0 - sq_w + overlap) to (x0 + overlap) in X
        # and from (y0 - sq_d + overlap) to (y0 + overlap) in Y
        left_cx = x0 - sq_w/2 + overlap
        left_cy = y0 - sq_d/2 + overlap
    
        # Right square: centered so it slightly overlaps the bottom-right corner
        right_cx = x3 + sq_w/2 - overlap
        right_cy = y0 - sq_d/2 + overlap
    
        left_square = (
            cq.Workplane("XY")
            .moveTo(left_cx, left_cy)
            .rect(sq_w, sq_d)
            .extrude(u_height)
        )
    
        right_square = (
            cq.Workplane("XY")
            .moveTo(right_cx, right_cy)
            .rect(sq_w, sq_d)
            .extrude(u_height)
        )
    
        # Combine all three parts
        result = u_shape.union(left_square).union(right_square)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00300037/gpt_generated.stl')
