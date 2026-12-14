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
        # L-bracket parameters
        width = 40       # total width of the L (horizontal leg)
        height = 60      # total height of the L (vertical leg)
        thickness = 8    # thickness of each arm of the L
        depth = 20       # extrusion depth (into the page)
    
        # Draw the L-shape profile as a closed wire on the XY plane
        # Starting from bottom-left corner, going clockwise
        result = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(width, 0)           # bottom edge (horizontal)
            .lineTo(width, thickness)   # right side of horizontal arm
            .lineTo(thickness, thickness)  # inner corner step
            .lineTo(thickness, height)  # up the vertical arm
            .lineTo(0, height)          # top of vertical arm
            .close()                    # back to origin
            .extrude(depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00996329/gpt_generated.stl')
