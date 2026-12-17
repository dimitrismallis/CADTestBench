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
        height = 0.01463
        outer_d = 1.5
        inner_d = 1.45232
    
        # Create outer cylinder
        ring = (
            cq.Workplane("XY")
            .circle(outer_d / 2)
            .extrude(height)
            # Cut inner hole
            .faces(">Z").workplane()
            .circle(inner_d / 2)
            .cutBlind(-height)
        )
        return ring
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
