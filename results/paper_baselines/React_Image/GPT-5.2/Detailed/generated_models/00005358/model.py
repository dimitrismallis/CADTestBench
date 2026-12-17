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
        height = 0.01463
        outer_d = 1.5
        inner_d = 1.45232
    
        outer_r = outer_d / 2.0
        inner_r = inner_d / 2.0
    
        ring = (
            cq.Workplane("XY")
            .circle(outer_r)
            .extrude(height)
            .faces(">Z")
            .workplane()
            .hole(inner_d)
        )
    
        return ring
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
