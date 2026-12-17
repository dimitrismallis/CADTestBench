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
        cyl_radius = 20
        cyl_height = 40
        oct_hole_diameter = 16  # Distance across flats of the octagon
    
        # Create the main cylinder
        result = (
            cq.Workplane("XY")
            .circle(cyl_radius)
            .extrude(cyl_height)
        )
    
        # Cut the octagonal hole through the cylinder
        result = (
            result
            .faces(">Z").workplane()
            .polygon(8, oct_hole_diameter)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
