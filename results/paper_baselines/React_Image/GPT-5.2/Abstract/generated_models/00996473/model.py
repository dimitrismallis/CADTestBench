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
        # --- Parameters (mm) ---
        length = 120.0
        width = 30.0
        thickness = 4.0
    
        hole_d = 4.0
        tri_side = 18.0  # side length of the triangular hole pattern
    
        # Equilateral triangle vertices (centered about origin)
        h = (math.sqrt(3) / 2.0) * tri_side
        tri_pts = [
            (-tri_side / 2.0, -h / 3.0),
            ( tri_side / 2.0, -h / 3.0),
            (0.0, 2.0 * h / 3.0),
        ]
    
        plate = (
            cq.Workplane("XY")
            .rect(length, width)
            .extrude(thickness)
        )
    
        result = (
            plate
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(tri_pts)
            .hole(hole_d)  # through-hole since no depth is given
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
