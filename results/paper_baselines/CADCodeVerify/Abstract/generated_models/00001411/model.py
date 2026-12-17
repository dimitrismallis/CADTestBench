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
        # Create a very long cylinder: radius 5mm, height 200mm
        result = cq.Workplane("XY").cylinder(height=200, radius=5)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
