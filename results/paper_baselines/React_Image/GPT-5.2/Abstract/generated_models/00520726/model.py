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
        # --- Parameters (mm) ---
        side = 10.0                  # square side length
        height = 19.0                # "almost twice" the side length
        wall = 1.2                   # shell wall thickness
        stud_d = 6.0                 # typical-ish for a 1x1 stud
        stud_h = height / 7.0        # about 1/7th of the square extrusion height
    
        # --- Model ---
        body = cq.Workplane("XY").rect(side, side).extrude(height)
    
        # Keep the top; hollow out the rest by removing the bottom face and shelling inward
        body = body.faces("<Z").shell(-wall)
    
        # Stud on top
        result = (
            body.faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .circle(stud_d / 2.0)
            .extrude(stud_h)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
