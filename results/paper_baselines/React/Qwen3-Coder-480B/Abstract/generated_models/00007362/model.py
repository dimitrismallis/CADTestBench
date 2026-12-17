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
        # Create a rectangular prism that is short, wide, and very long
        # Dimensions: short height, wide width, very long length
        short_height = 10.0
        wide_width = 50.0
        very_long_length = 200.0
    
        result = cq.Workplane("XY").box(very_long_length, wide_width, short_height)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
