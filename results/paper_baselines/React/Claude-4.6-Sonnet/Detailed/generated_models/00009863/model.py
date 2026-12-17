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
        length = 1.5
        width = 0.83721
        height = 0.07849
    
        # Create a rectangular prism centered in XY, base on XY plane (Z=0)
        result = cq.Workplane("XY").box(length, width, height, centered=(True, True, False))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
