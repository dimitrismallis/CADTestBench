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
        # Parameters
        big_diameter = 60
        big_height = 30
        small_diameter = 50  # slightly smaller
        small_height = 50    # larger in height
    
        # Create the big cylinder on XY
        result = (
            cq.Workplane("XY")
            .cylinder(big_height, big_diameter / 2)
        )
    
        # Attach the smaller, taller cylinder to the center of the base (bottom face)
        result = (
            result
            .faces("<Z").workplane()
            .cylinder(small_height, small_diameter / 2)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
