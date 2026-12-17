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
        # Create a circle of radius 10mm and extrude it by 20mm
        result = (
            cq.Workplane("XY")
            .circle(10)
            .extrude(20)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
