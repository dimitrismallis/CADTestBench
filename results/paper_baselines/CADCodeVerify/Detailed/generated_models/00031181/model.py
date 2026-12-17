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
        # Dimensions in meters
        length_m = 0.61135
        width_m = 0.36026
        height_m = 0.33843
    
        # Convert to millimeters
        length = length_m * 1000  # 611.35 mm
        width = width_m * 1000    # 360.26 mm
        height = height_m * 1000  # 338.43 mm
    
        # Create centered box
        result = cq.Workplane("XY").box(length, width, height, centered=True)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
