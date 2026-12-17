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
        side = 40.0
        thickness = 12.0
        cut_radius = 12.0
    
        # For a centered square, top-right corner is:
        corner = (side / 2.0, side / 2.0)
    
        # 1) Make the square block
        block = cq.Workplane("XY").rect(side, side).extrude(thickness)
    
        # 2) Cut a quarter-cylinder from the top-right corner (quadrant of a circle removed)
        result = (
            block
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(corner[0], corner[1])
            .circle(cut_radius)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
