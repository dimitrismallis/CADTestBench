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
        # Create a long cylinder (100mm length, 10mm radius)
        cylinder = cq.Workplane("XY").cylinder(100, 10)
        return cylinder
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
