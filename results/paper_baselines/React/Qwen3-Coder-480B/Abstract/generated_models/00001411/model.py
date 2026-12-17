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
        # Create a very long cylinder (10mm diameter, 100mm height)
        cylinder = cq.Workplane("XY").cylinder(100, 5)
        return cylinder
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
