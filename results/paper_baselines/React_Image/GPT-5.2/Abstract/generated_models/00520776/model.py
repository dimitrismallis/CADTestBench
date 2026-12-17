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
        # Parameters (mm)
        outer_radius = 10.0
        height = 20.0
    
        # "Very small hole"
        hole_radius = 0.5
    
        # Outer cylinder (positive extrusion)
        solid = (
            cq.Workplane("XY")
            .circle(outer_radius)
            .extrude(height)
        )
    
        # Small hole (negative extrusion / cut)
        solid = (
            solid
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .circle(hole_radius)
            .cutThruAll()
        )
    
        return solid
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
