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
        vert_width = 10      # width of vertical rectangle
        vert_height = 40     # height of vertical rectangle
        extrude_depth = 3    # extrusion depth
    
        # Horizontal rectangle: length ~1/4 of vertical height = 10mm
        horiz_length = vert_height / 4   # 10mm
        horiz_width = vert_width         # same width as vertical rectangle
    
        # The crossbar is positioned closer to the top of the vertical rectangle
        # Place it so its bottom edge is at 3/4 of the vertical height
        # i.e., bottom of crossbar at y = 0.75 * vert_height = 30mm
        # The vertical rect goes from y=0 to y=40 (centered: -20 to +20)
        # Let's work with centered=False for clarity
    
        # Vertical rectangle: from (0,0) to (vert_width, vert_height)
        # Horizontal rectangle: centered on x-axis of vertical rect, 
        # positioned closer to top
        # Bottom of crossbar at y = 30 (3/4 up), top at y = 40
    
        # Create vertical part
        vertical = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .rect(vert_width, vert_height, centered=False)
            .extrude(extrude_depth)
        )
    
        # The crossbar: same width (vert_width=10) in Y direction
        # Length (horiz_length=10) in X direction
        # Position: centered on the vertical rectangle's X center (x = vert_width/2 = 5)
        # Y position: from y=30 to y=40 (top portion)
        # But we want it to extend horizontally beyond the vertical rect
        # The crossbar extends in X direction, centered on vertical rect center
        # So crossbar X: from (vert_width/2 - horiz_length/2) to (vert_width/2 + horiz_length/2)
        # = from 0 to 10 (same as vertical rect width since horiz_length = vert_width = 10)
    
        # Actually, let me reconsider: the horizontal rectangle should extend BEYOND the vertical
        # to form a T shape. Let's make horiz_length larger - it's the horizontal span
        # The "length" of the horizontal bar should be ~1/4 of the vertical height = 10mm
        # But that's the same as the vertical width... Let me make it extend on both sides
    
        # Let me redefine: horiz_length is the total horizontal extent = 10mm
        # centered on the vertical rect's center x = 5
        # So it goes from x = 0 to x = 10 (same as vertical - not much of a T)
    
        # Better interpretation: horiz_length = 1/4 of vert_height = 10mm on EACH side
        # Total horizontal bar = vert_width + 2 * horiz_length = 10 + 20 = 30mm
        # That makes a proper T shape
    
        horiz_total = vert_width + 2 * horiz_length  # 30mm total
    
        # Crossbar Y position: closer to top, from y=30 to y=40
        crossbar_y_bottom = 0.75 * vert_height  # 30mm
    
        # Crossbar centered on vertical rect's x center
        crossbar_x_center = vert_width / 2  # 5mm
    
        # Create horizontal crossbar
        horizontal = (
            cq.Workplane("XY")
            .moveTo(crossbar_x_center - horiz_total/2, crossbar_y_bottom)
            .rect(horiz_total, horiz_width, centered=False)
            .extrude(extrude_depth)
        )
    
        # Union the two parts
        result = vertical.union(horizontal)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00998300/gpt_generated.stl')
