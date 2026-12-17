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
        # Create a square base and extrude it extensively
        result = cq.Workplane("XY").rect(10, 10).extrude(50)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
