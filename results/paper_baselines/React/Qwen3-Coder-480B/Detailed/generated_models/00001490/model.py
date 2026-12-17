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
        # Define parameters
        cylinder_height = 0.48649
        cylinder_radius = 0.75
        cutout_diameter = 0.243243243243244
        cutout_radius = cutout_diameter / 2
    
        # Create cylinder
        result = cq.Workplane("XY").cylinder(cylinder_height, cylinder_radius)
    
        # Add central cutout through entire height
        result = result.faces(">Z").workplane().hole(cutout_diameter)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
