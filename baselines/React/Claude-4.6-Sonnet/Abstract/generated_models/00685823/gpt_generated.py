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
        side = 50.0      # square side length
        radius = 20.0    # radius of the circular cutout
        height = 15.0    # extrusion height
    
        # The square goes from (0,0) to (side, side)
        # Top-right corner is at (side, side)
        # Arc starts at (side, side - radius) on the right edge
        # Arc ends at (side - radius, side) on the top edge
        # Arc midpoint (at 45 degrees from top-right corner, inward):
        arc_mid_x = side - radius * math.sin(math.radians(45))
        arc_mid_y = side - radius * math.cos(math.radians(45))
    
        # Draw the profile as a closed wire
        result = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(side, 0)                          # bottom edge
            .lineTo(side, side - radius)              # right edge up to arc start
            .threePointArc(
                (arc_mid_x, arc_mid_y),               # midpoint of arc
                (side - radius, side)                 # arc end on top edge
            )
            .lineTo(0, side)                          # top edge left
            .close()                                  # left edge back to start
            .extrude(height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00685823/gpt_generated.stl')
