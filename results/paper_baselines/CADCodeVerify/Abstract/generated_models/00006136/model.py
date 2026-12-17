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
        # Parameters for the right triangle
        a = 40  # base length
        b = 30  # height
        thickness = 10  # extrusion thickness
    
        # Draw right triangle on XY plane with right angle at (0,0)
        result = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(a, 0)
            .lineTo(0, b)
            .close()
            .extrude(thickness)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
