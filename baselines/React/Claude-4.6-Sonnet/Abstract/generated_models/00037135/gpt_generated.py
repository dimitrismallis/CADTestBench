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
        # Bench dimensions
        depth = 400       # Z-axis extrusion depth (bench depth/length)
    
        # 'h' shape profile dimensions (in XY plane)
        # The 'h' has:
        #   - Left vertical bar (full height)
        #   - A horizontal crossbar connecting left to right at mid-height
        #   - Right vertical bar (lower half only)
    
        total_width = 200    # total width of the 'h'
        total_height = 150   # total height of the 'h'
        stroke_w = 25        # thickness of each stroke
        arch_y = 80          # Y position where the arch/crossbar starts (from bottom)
    
        # Define the 'h' shape as a closed polygon
        # Going clockwise from bottom-left:
    
        # Left vertical bar: x from 0 to stroke_w, y from 0 to total_height
        # Right vertical bar: x from (total_width - stroke_w) to total_width, y from 0 to arch_y
        # Crossbar: connects left bar to right bar at arch_y to (arch_y + stroke_w)
    
        h_pts = [
            # Start at bottom-left of left bar
            (0, 0),
            # Bottom-right of left bar
            (stroke_w, 0),
            # Go up to where crossbar meets left bar (inner bottom of crossbar)
            (stroke_w, arch_y),
            # Go right along bottom of crossbar to right bar
            (total_width - stroke_w, arch_y),
            # Go down to bottom of right bar
            (total_width - stroke_w, 0),
            # Bottom-right corner
            (total_width, 0),
            # Go up right bar to top of right bar
            (total_width, arch_y + stroke_w),
            # Go left along top of crossbar
            (stroke_w, arch_y + stroke_w),
            # Continue up left bar to top
            (stroke_w, total_height),
            # Wait - need to go to top-left of left bar
            # Actually the left bar goes full height
            # Top-right of left bar
            (stroke_w, total_height),
            # Top-left of left bar
            (0, total_height),
            # Back to start
        ]
    
        # Remove duplicate point
        h_pts = [
            (0, 0),
            (stroke_w, 0),
            (stroke_w, arch_y),
            (total_width - stroke_w, arch_y),
            (total_width - stroke_w, 0),
            (total_width, 0),
            (total_width, arch_y + stroke_w),
            (stroke_w, arch_y + stroke_w),
            (stroke_w, total_height),
            (0, total_height),
        ]
    
        # Create the 'h' profile as a wire and extrude
        # We'll use the polygon approach with lineTo
        result = (
            cq.Workplane("XY")
            .moveTo(h_pts[0][0], h_pts[0][1])
            .lineTo(h_pts[1][0], h_pts[1][1])
            .lineTo(h_pts[2][0], h_pts[2][1])
            .lineTo(h_pts[3][0], h_pts[3][1])
            .lineTo(h_pts[4][0], h_pts[4][1])
            .lineTo(h_pts[5][0], h_pts[5][1])
            .lineTo(h_pts[6][0], h_pts[6][1])
            .lineTo(h_pts[7][0], h_pts[7][1])
            .lineTo(h_pts[8][0], h_pts[8][1])
            .lineTo(h_pts[9][0], h_pts[9][1])
            .close()
            .extrude(depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00037135/gpt_generated.stl')
