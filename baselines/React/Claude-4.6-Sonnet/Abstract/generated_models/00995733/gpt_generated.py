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
        # L-shaped object parameters
        # Vertical section: tall, slightly curved on the outer edge
        vert_height = 60.0      # height of vertical section
        vert_width = 15.0       # width of vertical section
    
        # Horizontal section: significantly smaller
        horiz_length = 25.0     # length of horizontal section (much smaller than vert_height)
        horiz_height = 10.0     # thickness of horizontal section
    
        # Extrusion depth
        depth = 12.0
    
        # Curve amount for the vertical section (slight bow outward)
        curve_sag = 3.0
    
        # Draw the L-shape profile on XY plane
        # Starting from bottom-left corner, going clockwise
        # The L sits with vertical part going up, horizontal part going right at bottom
    
        # Points of the L outline:
        # Bottom-left of vertical section (origin)
        # Bottom-right of horizontal section
        # Top-right of horizontal section
        # Inner corner (where horizontal meets vertical)
        # Top-right of vertical section
        # Top-left of vertical section (with curve)
        # Back to origin
    
        result = (
            cq.Workplane("XY")
            .moveTo(0, 0)                                    # bottom-left of vertical section
            .lineTo(horiz_length, 0)                         # bottom of horizontal section (right end)
            .lineTo(horiz_length, horiz_height)              # right side of horizontal section (up)
            .lineTo(vert_width, horiz_height)                # top of horizontal section going left to inner corner
            .lineTo(vert_width, vert_height)                 # right side of vertical section going up
            .sagittaArc((0, vert_height), -curve_sag)        # curved top of vertical section (slight curve)
            .close()                                         # back to origin (left side of vertical section)
            .extrude(depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00995733/gpt_generated.stl')
