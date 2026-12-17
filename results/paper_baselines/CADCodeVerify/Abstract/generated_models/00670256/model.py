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
        length = 40.0
        width = 20.0
        height = 10.0
        wall = 2.0
    
        # Create a rectangular box and shell it to make a pipe
        result = (
            cq.Workplane("XY")
            .box(length, width, height)
            .faces("|Z")         # select both end faces (open both ends)
            .shell(-wall)        # negative for inward shell
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
