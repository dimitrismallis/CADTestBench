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
        # Dimensions given in meters; CadQuery units are mm by default
        length = 0.61135 * 1000  # mm
        width  = 0.36026 * 1000  # mm
        height = 0.33843 * 1000  # mm
    
        result = cq.Workplane("XY").box(length, width, height, centered=True)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
