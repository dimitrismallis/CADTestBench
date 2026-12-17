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
        # Define dimensions
        width = 10  # mm
        length = 2 * width  # twice the width
        height = 5  # mm
    
        # Create square and extrude
        result = (
            cq.Workplane("XY")
            .rect(length, width)  # Create rectangle with length=2*width
            .extrude(height)      # Extrude to create 3D box
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
