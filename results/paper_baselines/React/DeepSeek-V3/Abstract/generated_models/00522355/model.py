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
        outer_diameter = 50
        inner_diameter = 45
        height = 30
        base_thickness = 2
        hole_diameter = 5
    
        # Create base plate with center hole first
        result = (
            cq.Workplane("XY")
            .circle(outer_diameter/2)
            .extrude(base_thickness)
            .faces(">Z")
            .workplane()
            .hole(hole_diameter)
        )
    
        # Create hollow cylinder on top of base plate
        final_result = (
            result
            .faces(">Z")
            .workplane()
            .circle(outer_diameter/2)
            .circle(inner_diameter/2)
            .extrude(height)
        )
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
