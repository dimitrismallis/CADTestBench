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
        outer_diameter = 0.988192
        height = 0.75
        oct_hole_diameter = 0.79436
        oct_sides = 8
    
        # Create the main cylinder
        result = (
            cq.Workplane("XY")
            .circle(outer_diameter / 2)
            .extrude(height)
        )
    
        # Cut the octagonal hole through the cylinder
        result = (
            result
            .faces(">Z")
            .workplane()
            .polygon(oct_sides, oct_hole_diameter)
            .cutBlind(-height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
