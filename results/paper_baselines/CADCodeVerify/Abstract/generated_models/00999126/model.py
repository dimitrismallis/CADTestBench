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
        height = 20
        width = 3 * height
        thickness = 4  # extrusion depth
    
        # Cutout sizes
        cutout_height = height / 2
        left_cutout_width = width / 6
        right_cutout_width = left_cutout_width / 3
    
        # Main rectangle sketch
        s = (
            cq.Sketch()
            .rect(width, height)
            # Left cutout (on left edge, vertically centered)
            .push([( -width/2 + left_cutout_width/2, 0 )])
            .rect(left_cutout_width, cutout_height, mode="s")
            # Right cutout (on right edge, vertically centered)
            .push([( width/2 - right_cutout_width/2, 0 )])
            .rect(right_cutout_width, cutout_height, mode="s")
        )
    
        result = cq.Workplane("XY").placeSketch(s).extrude(thickness)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
