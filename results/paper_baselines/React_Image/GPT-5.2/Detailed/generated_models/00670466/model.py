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
        # Parameters (units as provided by the prompt)
        base = 0.150756
        tri_h = 1.5
        extrude_h = 0.188445
    
        # Define an isosceles triangle:
        # Base endpoints at (-base/2, 0) and (base/2, 0), apex at (0, tri_h)
        p1 = (-base / 2.0, 0.0)
        p2 = ( base / 2.0, 0.0)
        p3 = (0.0, tri_h)
    
        tri = (
            cq.Workplane("XY")
            .moveTo(*p1)
            .lineTo(*p2)
            .lineTo(*p3)
            .close()
            .extrude(extrude_h)
        )
    
        return tri
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
