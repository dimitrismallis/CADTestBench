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
        # Create a square with 0.02812 units length and width
        square = cq.Workplane("XY").rect(0.02812, 0.02812)
    
        # Extrude the square to 0.75 units height
        extruded = square.extrude(0.75)
    
        return extruded
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
