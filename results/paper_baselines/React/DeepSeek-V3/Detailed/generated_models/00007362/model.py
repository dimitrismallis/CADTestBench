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
        # Create a rectangular prism centered at origin
        prism = (
            cq.Workplane("XY")
            .box(0.75, 0.06429, 0.03929)
        )
        return prism
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
