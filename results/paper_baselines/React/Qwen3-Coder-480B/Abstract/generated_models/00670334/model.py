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
        # Create a rectangular sketch and extrude it
        result = cq.Workplane("XY").rect(20, 10).extrude(5)
    
        # Add a circular hole at the center
        result = result.faces(">Z").workplane().hole(3)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
