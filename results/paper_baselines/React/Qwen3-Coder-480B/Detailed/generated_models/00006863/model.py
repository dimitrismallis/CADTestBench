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
        # Define the dimensions
        length = 0.66788
        width = 0.75
        height = 0.32847
    
        # Create the extruded rectangle
        result = cq.Workplane("XY").rect(length, width).extrude(height)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
