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
        height = 0.75
        outer_d = 0.85714
        inner_d = 0.535714
    
        outer_r = outer_d / 2.0
        inner_r = inner_d / 2.0
    
        result = (
            cq.Workplane("XY")
            .circle(outer_r)
            .extrude(height)                 # extrudes along +Z from Z=0
            .faces(">Z").workplane()
            .circle(inner_r)
            .cutThruAll()
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
