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
        bulb_d = 0.358436
        bulb_r = bulb_d / 2
        stem_w = 0.192347
        stem_h = 7 * 0.592709  # height is 7 times the width (width given as 0.592709)
        overlap = 0.02193
        hole_d = 0.052367
        hole_r = hole_d / 2
        hole_offset = 0.048552
        thickness = 0.029536
    
        # The bulb is at (0,0)
        # The rectangle is placed so its bottom edge overlaps the bulb by 'overlap'
        # Place rectangle vertically above the bulb, centered horizontally
    
        # The bottom of the rectangle is at y = bulb_r - overlap
        rect_bottom_y = bulb_r - overlap
        rect_top_y = rect_bottom_y + stem_h
    
        # The rectangle is centered at x=0
        rect_left_x = -stem_w / 2
        rect_right_x = stem_w / 2
    
        # The hole is centered horizontally, and offset from the top edge
        hole_center_y = rect_top_y - hole_offset - hole_r
    
        # Start a 2D sketch: draw bulb and stem as a single closed profile
        # We'll use a polyline for the rectangle and a tangent arc for the bulb
    
        # Points for rectangle (starting from bottom left, CCW)
        pts = [
            (rect_left_x, rect_bottom_y),  # bottom left
            (rect_left_x, rect_top_y),     # top left
            (rect_right_x, rect_top_y),    # top right
            (rect_right_x, rect_bottom_y), # bottom right
        ]
    
        # Create the closed profile
        wp = cq.Workplane("XY")
        # Start at bottom left of rectangle
        wp = wp.moveTo(*pts[0])
        # Draw up to top left
        wp = wp.lineTo(*pts[1])
        # Draw to top right
        wp = wp.lineTo(*pts[2])
        # Draw down to bottom right
        wp = wp.lineTo(*pts[3])
        # Now, from bottom right, draw an arc along the bulb back to bottom left
        # The arc is a portion of the circle centered at (0,0), radius bulb_r
        # Find the angles for the arc start and end
        angle1 = math.degrees(math.atan2(rect_right_x, rect_bottom_y))
        angle2 = math.degrees(math.atan2(rect_left_x, rect_bottom_y))
        # The arc goes from (rect_right_x, rect_bottom_y) to (rect_left_x, rect_bottom_y)
        # Use threePointArc to go through the bottom of the bulb
        # The bottom of the bulb is at (0, -bulb_r)
        wp = wp.threePointArc((0, -bulb_r), (rect_left_x, rect_bottom_y))
        wp = wp.close()
    
        # Extrude the profile
        solid = wp.extrude(thickness)
    
        # Cut the hole near the top of the stem
        # The hole should be centered at (0, hole_center_y)
        result = solid.faces(">Z").workplane(origin=(0,0,0)).center(0, hole_center_y).hole(hole_d)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00998074/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00998074/gpt_generated.step')
