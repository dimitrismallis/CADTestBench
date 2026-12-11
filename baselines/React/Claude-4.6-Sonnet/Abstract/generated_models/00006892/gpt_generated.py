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
        length = 100  # long dimension (X)
        width = 30    # width (Y)
        height = 20   # height (Z)
    
        # Create the long rectangular prism
        prism = cq.Workplane("XY").box(length, width, height)
    
        # Create a semi-circle cutter that runs along the length (X-axis)
        # The semi-circle will be cut from the top face, centered in Y and Z
        semi_circle_radius = width / 4  # radius of the semi-circle cut
    
        # Create the semi-circle profile on the YZ plane (perpendicular to length)
        # Then extrude it along the X-axis (length direction)
        cutter = (
            cq.Workplane("YZ")
            .workplane(offset=-length / 2)  # start at one end
            .moveTo(0, height / 2)          # start at top center
            .threePointArc(
                (semi_circle_radius, height / 2),   # right point
                (0, height / 2 - semi_circle_radius) # bottom of arc
            )
            .close()
            .extrude(length)
        )
    
        # Subtract the cutter from the prism
        result = prism.cut(cutter)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00006892/gpt_generated.stl')
