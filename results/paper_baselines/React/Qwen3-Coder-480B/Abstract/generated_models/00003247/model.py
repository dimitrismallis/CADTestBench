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
        # Create a long rectangular prism
        result = cq.Workplane("XY").box(50, 10, 5)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
