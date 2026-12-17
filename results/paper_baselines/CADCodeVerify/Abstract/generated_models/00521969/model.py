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
        # Create a rounded square using Sketch API
        s = (
            cq.Sketch()
            .rect(20, 20)
            .vertices().fillet(3)
        )
        # Place the sketch and extrude
        result = cq.Workplane("XY").placeSketch(s).extrude(5)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
