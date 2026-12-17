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
        # Create a circle with radius 5mm and extrude it 10mm tall
        result = cq.Workplane("XY").circle(5).extrude(10)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
