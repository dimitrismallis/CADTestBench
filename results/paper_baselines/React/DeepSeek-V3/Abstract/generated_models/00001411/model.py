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
        # Create a very long cylinder (1000mm length, 10mm radius)
        cylinder = cq.Workplane("XY").cylinder(height=1000, radius=10)
        return cylinder
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
