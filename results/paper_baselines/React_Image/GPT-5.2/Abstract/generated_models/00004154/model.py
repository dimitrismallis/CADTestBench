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
        # Parameters (mm)
        length = 60.0
        width = 30.0
        corner_radius = 6.0
        height = 12.0
    
        # Make a 2D rounded-rectangle profile, then extrude
        result = (
            cq.Workplane("XY")
            .sketch()
            .rect(length, width)
            .vertices()
            .fillet(corner_radius)   # 2D fillet (sketch corners)
            .finalize()
            .extrude(height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
