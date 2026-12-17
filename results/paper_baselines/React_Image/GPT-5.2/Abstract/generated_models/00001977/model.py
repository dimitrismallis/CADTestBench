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
        side = 40.0     # mm
        height = 15.0   # mm extrusion
    
        # Equilateral triangle points centered roughly around origin
        h = math.sqrt(3) / 2 * side
        pts = [
            (-side / 2, -h / 3),
            ( side / 2, -h / 3),
            (0, 2 * h / 3),
        ]
    
        # Build triangle wire and extrude
        tri = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(height)
        )
    
        return tri
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
