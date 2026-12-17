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
        # Create a circle of radius 0.75 and extrude it by 0.20923 units
        result = (
            cq.Workplane("XY")
            .circle(0.75)
            .extrude(0.20923)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
