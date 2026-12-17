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
        bottom_width = 80.0   # longer base
        top_width = 40.0      # shorter base (centered)
        height = 30.0         # trapezoid height in Y
        thickness = 10.0      # extrusion in Z
    
        # Half-widths for symmetry about Y axis
        b = bottom_width / 2.0
        t = top_width / 2.0
    
        # Define an isosceles trapezoid in the XY plane:
        # bottom base at y=0, top base at y=height
        pts = [(-b, 0), (b, 0), (t, height), (-t, height)]
    
        result = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(thickness)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
