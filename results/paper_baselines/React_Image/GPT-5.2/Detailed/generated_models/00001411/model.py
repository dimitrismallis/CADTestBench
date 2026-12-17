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
        height = 1.5
        radius = 0.014425
    
        result = cq.Workplane("XY").cylinder(height, radius)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
