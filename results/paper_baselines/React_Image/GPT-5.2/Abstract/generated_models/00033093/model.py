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
        plate_len = 80.0   # X
        plate_wid = 40.0   # Y
        plate_thk = 6.0    # Z
    
        hole_d = 6.0
        hole_x_offset = 18.0   # symmetric about Y-axis (centerline), offset from center
        hole_y_offset = 0.0    # slight offset from X-axis centerline; change to e.g. 4.0 if desired
    
        # --- Base plate: sketch then extrude ---
        plate = (
            cq.Workplane("XY")
            .rect(plate_len, plate_wid)
            .extrude(plate_thk)
        )
    
        # --- Cut two symmetric holes ---
        result = (
            plate
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(hole_x_offset, hole_y_offset), (-hole_x_offset, hole_y_offset)])
            .circle(hole_d / 2.0)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
