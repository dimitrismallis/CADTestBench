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
        # Parameters
        r = 12.0          # circle radius (mm)
        offset = 14.0     # center-to-center offset (mm) -> overlap since offset < 2*r
        height = 20.0     # extrusion height (mm)
    
        # Two overlapping circles, fused into one profile, then extruded
        result = (
            cq.Workplane("XY")
            .circle(r)
            .center(offset, 0)
            .circle(r)
            .extrude(height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
