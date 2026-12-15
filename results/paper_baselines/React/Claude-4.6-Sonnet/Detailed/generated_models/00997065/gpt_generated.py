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
        sq_length = 1.1056    # X dimension of central square
        sq_width = 1.22951    # Y dimension of central square
    
        rect_length = 1.76342   # Y dimension of side rectangles (along edge)
        rect_width = 0.368852   # X dimension of side rectangles (protrusion)
        # Note: "height is twice its width" = 2 * 0.368852 = 0.737704
        # This might mean the rectangle protrusion is 0.737704 instead
        # But let's use rect_width as the protrusion for now
    
        extrude_depth = 0.122951
    
        # The central square is centered at origin
        # Square spans: X from -sq_length/2 to +sq_length/2
        #               Y from -sq_width/2 to +sq_width/2
    
        # Side rectangles are centered along horizontal centerline (Y=0)
        # Left rectangle protrudes to the left: X from -sq_length/2 - rect_width to -sq_length/2
        # Right rectangle protrudes to the right: X from +sq_length/2 to +sq_length/2 + rect_width
        # Each rectangle spans Y from -rect_length/2 to +rect_length/2
    
        half_sq_x = sq_length / 2
        half_sq_y = sq_width / 2
        half_rect_y = rect_length / 2
    
        # Build the profile as a closed wire using vertices
        # The shape is like a plus/cross but only left and right extensions
        # Going clockwise from top-left of the shape:
    
        # The combined shape vertices (going counterclockwise):
        # Start at top-left of left rectangle
        pts = [
            (-half_sq_x - rect_width, half_rect_y),   # top-left of left rect
            (-half_sq_x, half_rect_y),                  # top-right of left rect / where it meets square
            (-half_sq_x, half_sq_y),                    # top-left of square
            (half_sq_x, half_sq_y),                     # top-right of square
            (half_sq_x, half_rect_y),                   # top-left of right rect
            (half_sq_x + rect_width, half_rect_y),      # top-right of right rect
            (half_sq_x + rect_width, -half_rect_y),     # bottom-right of right rect
            (half_sq_x, -half_rect_y),                  # bottom-left of right rect
            (half_sq_x, -half_sq_y),                    # bottom-right of square
            (-half_sq_x, -half_sq_y),                   # bottom-left of square
            (-half_sq_x, -half_rect_y),                 # bottom-right of left rect
            (-half_sq_x - rect_width, -half_rect_y),    # bottom-left of left rect
        ]
    
        # Create the profile using polyline and close it
        result = (
            cq.Workplane("XY")
            .moveTo(pts[0][0], pts[0][1])
            .polyline(pts[1:])
            .close()
            .extrude(extrude_depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00997065/gpt_generated.stl')
