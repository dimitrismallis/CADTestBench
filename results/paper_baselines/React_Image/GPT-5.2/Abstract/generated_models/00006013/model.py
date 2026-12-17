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
        length = 120.0   # "large" rectangle length
        width  = 80.0    # "large" rectangle width
        height = 2.0     # "marginal" extrusion
    
        result = (
            cq.Workplane("XY")
            .rect(length, width)
            .extrude(height)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
