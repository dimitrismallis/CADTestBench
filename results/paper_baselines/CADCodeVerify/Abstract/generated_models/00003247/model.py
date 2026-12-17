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
        # Create a long rectangular prism: 100mm x 20mm x 10mm
        result = cq.Workplane("XY").box(100, 20, 10)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
