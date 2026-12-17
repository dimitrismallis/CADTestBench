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
        # Create a square base 1.5 x 1.5 units, extruded to 0.75 units high
        result = cq.Workplane("XY").box(1.5, 1.5, 0.75)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
