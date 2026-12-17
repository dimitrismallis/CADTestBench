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
        # Create cylinder with height 0.375 and diameter 1.5 (radius 0.75)
        cylinder = cq.Workplane("XY").cylinder(0.375, 0.75)
    
        # Add circular cutout at center with diameter 0.237219 (radius 0.1186095)
        result = cylinder.faces(">Z").workplane().hole(0.237219)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
