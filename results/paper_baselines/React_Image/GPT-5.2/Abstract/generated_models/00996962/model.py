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
        plate_h = 60.0                 # height of the front profile (Y extent of sketch on XY is height along Y)
        plate_w = (2.0 / 3.0) * plate_h  # width about 2/3 of height
        plate_t = 10.0                 # extrusion thickness (Z)
    
        slot_w = 10.0                  # slot width (X direction on front face)
        slot_h = plate_h               # run from bottom to top of the front profile
    
        # --- Base plate ---
        plate = cq.Workplane("XY").rect(plate_w, plate_h).extrude(plate_t)
    
        # --- Slot cut on the "front" face (max +Y face), through all in Y ---
        result = (
            plate
            .faces(">Y").workplane(centerOption="CenterOfMass")
            .rect(slot_w, slot_h)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
