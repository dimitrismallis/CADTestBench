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
        side = 20.0          # square side length (mm)
        height = 150.0       # extensive extrusion height (mm)
    
        # Model: square -> extensive extrusion
        result = (
            cq.Workplane("XY")
            .rect(side, side)     # square profile centered at origin
            .extrude(height)      # tall extrusion in +Z
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
