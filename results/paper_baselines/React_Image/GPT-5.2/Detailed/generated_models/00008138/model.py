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
        # Parameters (units as provided)
        height = 0.75
        outer_d = 0.07812
        inner_d = 0.046741
    
        outer_r = outer_d / 2.0
        inner_r = inner_d / 2.0
    
        # Create hollow cylinder by cutting inner from outer
        hollow = (
            cq.Workplane("XY")
            .circle(outer_r).extrude(height)
            .faces(">Z").workplane()
            .circle(inner_r).cutThruAll()
            # translate up by half height (as requested)
            .translate((0, 0, height / 2.0))
        )
    
        return hollow
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
