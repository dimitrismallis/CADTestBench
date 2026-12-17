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
        # Create a long cylinder with diameter 10mm and height 50mm
        cylinder = cq.Workplane("XY").cylinder(50, 5)
        return cylinder
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
