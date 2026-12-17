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
        # Short cylinder with very large diameter
        # Large diameter: 200mm, Short height: 20mm
        large_diameter = 200  # very large diameter
        short_height = 20     # short height
    
        result = cq.Workplane("XY").cylinder(short_height, large_diameter / 2)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
