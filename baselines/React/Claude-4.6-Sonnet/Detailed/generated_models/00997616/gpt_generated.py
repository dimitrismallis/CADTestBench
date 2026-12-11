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
        rect_width = 1.30586
        rect_height = 0.616516
        total_height = 1.25576
        tri_height = total_height - rect_height  # 0.639244
    
        corner_base = 0.019678
        corner_height = 0.101205
    
        extrude_depth = 0.023051
    
        # Build the profile polygon vertices
        # Rectangle bottom at y=0, centered horizontally at x = rect_width/2
        # Going counterclockwise:
        half_w = rect_width / 2.0
        apex_x = half_w  # centered
        apex_y = total_height
    
        # Vertices of the pentagon shape with corner cuts
        # Bottom edge goes from (corner_base, 0) to (rect_width - corner_base, 0)
        # Left side: from (0, corner_height) up to (0, rect_height)
        # Top-left: (0, rect_height)
        # Apex: (half_w, total_height)
        # Top-right: (rect_width, rect_height)
        # Right side down to: (rect_width, corner_height)
        # Bottom-right cut: (rect_width - corner_base, 0)
        # Bottom-left cut: (corner_base, 0)
        # Back to (0, corner_height)
    
        pts = [
            (0, corner_height),
            (0, rect_height),
            (apex_x, apex_y),
            (rect_width, rect_height),
            (rect_width, corner_height),
            (rect_width - corner_base, 0),
            (corner_base, 0),
        ]
    
        # Create the 2D profile using CadQuery
        # Use the Workplane wire approach
        result = (
            cq.Workplane("XY")
            .moveTo(pts[0][0], pts[0][1])
            .lineTo(pts[1][0], pts[1][1])
            .lineTo(pts[2][0], pts[2][1])
            .lineTo(pts[3][0], pts[3][1])
            .lineTo(pts[4][0], pts[4][1])
            .lineTo(pts[5][0], pts[5][1])
            .lineTo(pts[6][0], pts[6][1])
            .close()
            .extrude(extrude_depth)
        )
    
        # Rotate -90 degrees around Z-axis
        result = result.rotate((0, 0, 0), (0, 0, 1), -90)
    
        # Translate to (0.605354, -0.75, 0)
        # First find the current center of the bounding box to understand offset needed
        # After rotation, the shape's center needs to be at (0.605354, -0.75, 0)
        bb = result.val().BoundingBox()
        current_center_x = (bb.xmin + bb.xmax) / 2
        current_center_y = (bb.ymin + bb.ymax) / 2
        current_center_z = (bb.zmin + bb.zmax) / 2
    
        dx = 0.605354 - current_center_x
        dy = -0.75 - current_center_y
        dz = 0 - current_center_z
    
        result = result.translate((dx, dy, dz))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00997616/gpt_generated.stl')
