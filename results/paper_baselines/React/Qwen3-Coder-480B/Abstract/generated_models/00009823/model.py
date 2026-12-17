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
        # Create a hexagon shape by extruding a hexagon wire
        hexagon = cq.Workplane("XY").polygon(6, 10).extrude(5)
        return hexagon
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
