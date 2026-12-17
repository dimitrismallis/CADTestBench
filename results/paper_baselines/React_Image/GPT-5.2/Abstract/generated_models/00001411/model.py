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
        radius = 10.0
        length = 300.0  # "very long" relative to radius
    
        result = cq.Workplane("XY").circle(radius).extrude(length)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
