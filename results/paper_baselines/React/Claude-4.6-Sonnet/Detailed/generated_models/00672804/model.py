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
        # Create a square base: 1.5 x 1.5 x 0.1125
        result = (
            cq.Workplane("XY")
            .rect(1.5, 1.5)
            .extrude(0.1125)
            .faces(">Z")
            .workplane()
            .hole(0.15)  # diameter = 0.15, through all
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
