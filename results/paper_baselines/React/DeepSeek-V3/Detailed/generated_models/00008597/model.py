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
        # Create a square with 1.5x1.5 dimensions and extrude to 0.75 height
        result = cq.Workplane("XY").box(1.5, 1.5, 0.75)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
