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
        diameter = 1.5
        radius = diameter / 2
        height = 0.440903
    
        # Create a cylinder along the X-axis
        result = cq.Workplane("XY").cylinder(height, radius, direct=(1, 0, 0))
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
