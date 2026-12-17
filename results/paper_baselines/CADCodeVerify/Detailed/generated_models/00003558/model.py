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
        # Dimensions in units (assumed mm unless otherwise specified)
        length = 0.59437
        width = 0.44577
        height = 0.37148
    
        # Create a centered box
        result = cq.Workplane("XY").box(length, width, height)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
