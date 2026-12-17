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
        cylinder_radius = 20.0
        cylinder_height = 30.0
        octagon_diameter = 20.0  # diameter of the circumscribed circle of the octagon
    
        # Step 1: Create the cylinder by extruding a circle
        result = (
            cq.Workplane("XY")
            .circle(cylinder_radius)
            .extrude(cylinder_height)
        )
    
        # Step 2: Create an octagonal hole by sketching a regular octagon on the top face
        # and negatively extruding (cutting) through the cylinder
        result = (
            result
            .faces(">Z")
            .workplane()
            .polygon(8, octagon_diameter)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
