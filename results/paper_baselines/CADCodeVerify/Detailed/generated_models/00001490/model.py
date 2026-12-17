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
        height = 0.48649
        radius = 0.75
        hole_diameter = 0.243243243243244
    
        # Create the main cylinder
        result = (
            cq.Workplane("XY")
            .cylinder(height, radius)
            .faces(">Z").workplane()
            .hole(hole_diameter)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
