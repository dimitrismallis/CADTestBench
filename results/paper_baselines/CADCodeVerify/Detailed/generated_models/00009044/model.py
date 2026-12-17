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
        cyl_height = 0.375
        cyl_diameter = 1.5
        hole_diameter = 0.237219
    
        # Create main cylinder
        result = (
            cq.Workplane("XY")
            .cylinder(cyl_height, cyl_diameter / 2)
        )
    
        # Add central hole
        result = (
            result
            .faces(">Z")
            .workplane()
            .hole(hole_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
