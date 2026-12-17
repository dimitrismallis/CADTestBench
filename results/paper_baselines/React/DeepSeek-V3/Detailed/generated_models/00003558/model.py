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
        # Create a rectangular prism with the specified dimensions
        box = cq.Workplane("XY").box(0.59437, 0.44577, 0.37148)
        return box
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
