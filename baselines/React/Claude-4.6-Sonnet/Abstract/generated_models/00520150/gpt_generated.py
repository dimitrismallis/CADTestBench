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
        # Define L-shape dimensions
        total_height = 60   # total height of the L
        total_width = 40    # total width of the L (bottom)
        thickness = 10      # thickness of the arms
        extrude_depth = 15  # extrusion depth
    
        # Draw the L-shape profile using line segments
        # Starting from bottom-left corner, going clockwise
        l_shape = (
            cq.Workplane("XY")
            .moveTo(0, 0)                          # bottom-left corner
            .lineTo(total_width, 0)                # bottom-right corner
            .lineTo(total_width, thickness)        # up to top of bottom arm
            .lineTo(thickness, thickness)          # left to inner corner
            .lineTo(thickness, total_height)       # up to top of vertical arm
            .lineTo(0, total_height)               # left to top-left corner
            .close()                               # back to start
            .extrude(extrude_depth)
        )
    
        return l_shape
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00520150/gpt_generated.stl')
