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
        # Create a cylinder with height 1.5 and radius 0.014425
        cylinder = cq.Workplane("XY").cylinder(height=1.5, radius=0.014425)
        return cylinder
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
