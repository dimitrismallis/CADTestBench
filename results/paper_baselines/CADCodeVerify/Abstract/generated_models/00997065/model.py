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
        square_size = 20
        rect_w = 4
        rect_h = 8
        extrude_depth = 3
    
        # Start sketch
        s = (
            cq.Sketch()
            .rect(square_size, square_size)
            # Left rectangle: center at (-square_size/2, 0)
            .push([( -square_size/2, 0 )]).rect(rect_w, rect_h)
            # Right rectangle: center at (+square_size/2, 0)
            .push([( square_size/2, 0 )]).rect(rect_w, rect_h)
        )
    
        # Place sketch and extrude
        result = cq.Workplane("XY").placeSketch(s).extrude(extrude_depth)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
