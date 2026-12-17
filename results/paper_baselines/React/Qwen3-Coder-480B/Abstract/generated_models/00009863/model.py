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
        # Create a rectangular prism that is short, wide, and long
        # Dimensions: short (height) = 10mm, wide = 100mm, long = 200mm
        result = cq.Workplane("XY").box(200, 100, 10)  # length, width, height
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
