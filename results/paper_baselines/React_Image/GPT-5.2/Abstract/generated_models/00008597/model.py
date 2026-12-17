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
        side = 20.0      # mm
        height = 10.0    # mm
    
        result = (
            cq.Workplane("XY")
            .rect(side, side)      # square profile
            .extrude(height)       # extrude in +Z
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
