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
        # Create a long cylinder: height=100mm, radius=10mm
        result = cq.Workplane("XY").cylinder(height=100, radius=10)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
