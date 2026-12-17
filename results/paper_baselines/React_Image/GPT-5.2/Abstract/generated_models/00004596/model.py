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
        length = 120.0          # long cylinder length
        outer_radius = 15.0     # outer radius
        inner_radius = 3.0      # small inner radius (hollow core)
    
        # Ensure valid geometry
        if inner_radius >= outer_radius:
            raise ValueError("inner_radius must be smaller than outer_radius")
    
        # Create hollow cylinder (tube) by extruding an annulus
        tube = (
            cq.Workplane("XY")
            .circle(outer_radius)
            .circle(inner_radius)
            .extrude(length)
        )
        return tube
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
