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
        cyl_radius = 10.0
        cyl_height = 30.0
    
        # Larger circle feature near the top
        ring_radius = 16.0          # larger than cylinder radius
        ring_offset_from_top = 3.0  # place circle slightly below top face
        ring_extrude = 6.0
    
        # Base cylinder
        result = (
            cq.Workplane("XY")
            .circle(cyl_radius)
            .extrude(cyl_height)
        )
    
        # Larger circle placed near the top of the cylinder and extruded
        result = (
            result
            .faces(">Z")
            .workplane(offset=-ring_offset_from_top)
            .circle(ring_radius)
            .extrude(ring_extrude, combine=True)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
