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
        length = 0.375      # long diagonal
        width = 0.11438     # short diagonal
        height = 0.75       # extrusion height
    
        # Vertices of the rhombus centered at origin
        # Diagonals cross at origin, vertices at (±length/2, 0) and (0, ±width/2)
        pts = [
            ( length/2, 0 ),
            ( 0, width/2 ),
            ( -length/2, 0 ),
            ( 0, -width/2 ),
            ( length/2, 0 )  # close the loop
        ]
    
        result = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(height)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
