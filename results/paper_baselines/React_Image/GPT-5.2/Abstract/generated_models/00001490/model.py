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
        cyl_d = 80.0      # large diameter
        cyl_h = 20.0      # short height (diameter > height)
        hole_d = 12.0     # small central cutout
    
        # Model: cylinder with through-hole
        result = (
            cq.Workplane("XY")
            .circle(cyl_d / 2)
            .extrude(cyl_h)
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .hole(hole_d)  # through-hole by default (through the solid)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
