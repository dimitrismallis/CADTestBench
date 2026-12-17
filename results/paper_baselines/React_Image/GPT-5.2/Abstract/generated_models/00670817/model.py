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
        base_radius = 20.0
        thickness = 3.0
        hole_radius = base_radius / 2.0
    
        result = (
            cq.Workplane("XY")
            .circle(base_radius)
            .extrude(thickness)
            .faces(">Z")
            .workplane()
            .hole(2.0 * hole_radius)  # hole() takes diameter
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
