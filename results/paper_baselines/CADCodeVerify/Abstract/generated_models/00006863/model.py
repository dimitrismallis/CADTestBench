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
        # Parameters for the rectangle
        rect_width = 40
        rect_height = 20
        extrude_depth = 10
    
        # Create a rectangle and extrude it
        result = (
            cq.Workplane("XY")
            .rect(rect_width, rect_height)
            .extrude(extrude_depth)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
