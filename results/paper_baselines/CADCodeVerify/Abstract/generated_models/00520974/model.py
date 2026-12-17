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
        # Parameters
        side = 20  # mm, can be any positive value
        extrusion = 2 * side
    
        # Create a square and extrude it
        result = (
            cq.Workplane("XY")
            .rect(side, side)
            .extrude(extrusion)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
