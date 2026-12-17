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
        length = 60.0   # X
        width = 40.0    # Y
        thickness = 6.0 # Z
        hole_d = 12.0
    
        result = (
            cq.Workplane("XY")
            .box(length, width, thickness)           # centered at origin
            .faces(">Z").workplane()
            .hole(hole_d)                            # centered hole, thru all by default
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
