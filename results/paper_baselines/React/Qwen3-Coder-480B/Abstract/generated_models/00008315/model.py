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
        # Create a rectangular prism that is tall, very long, and very narrow
        # Dimensions: narrow width, tall height, long depth
        width = 5    # Very narrow
        height = 100 # Tall
        depth = 50   # Very long
    
        result = cq.Workplane("XY").box(width, depth, height)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
