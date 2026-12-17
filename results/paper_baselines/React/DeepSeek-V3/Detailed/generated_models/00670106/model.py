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
        # Create cylinder with diameter 1.5 (radius 0.75) and height 0.440903 along X-axis
        cylinder = cq.Workplane("YZ").cylinder(height=0.440903, radius=0.75, direct=(1,0,0))
        return cylinder
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
