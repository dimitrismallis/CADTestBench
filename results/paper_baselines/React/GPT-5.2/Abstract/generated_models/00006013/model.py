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
        length = 200.0   # large rectangle length (X)
        width  = 120.0   # large rectangle width (Y)
        thickness = 2.0  # marginal extrusion (Z)
    
        result = (
            cq.Workplane("XY")
            .rect(length, width)
            .extrude(thickness)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
