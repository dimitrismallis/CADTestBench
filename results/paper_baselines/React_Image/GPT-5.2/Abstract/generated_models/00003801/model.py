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
        outer_radius = 25.0
        inner_radius = 15.0
        height = 10.0
    
        # Annulus profile and extrusion
        result = (
            cq.Workplane("XY")
            .circle(outer_radius)
            .circle(inner_radius)   # second circle creates inner wire
            .extrude(height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
