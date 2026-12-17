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
        # Create rectangular block with given dimensions
        result = cq.Workplane("XY").box(0.75, 0.1875, 0.00391)
    
        # Add centered hole on top face
        result = result.faces(">Z").workplane().hole(0.12512)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
