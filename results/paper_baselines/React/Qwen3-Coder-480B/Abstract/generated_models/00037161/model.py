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
        # Create a square base (10x10x1 mm)
        square = cq.Workplane("XY").box(10, 10, 1)
    
        # Cut a tiny rectangle hole in the center
        result = square.faces(">Z").workplane().rect(2, 1).cutBlind(-1)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
