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
        side = 40.0        # square side length
        thickness = 3.0    # slight extrusion
        hole_d = 1.0       # very small hole diameter
    
        result = (
            cq.Workplane("XY")
            .rect(side, side)
            .extrude(thickness)
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .hole(hole_d)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
