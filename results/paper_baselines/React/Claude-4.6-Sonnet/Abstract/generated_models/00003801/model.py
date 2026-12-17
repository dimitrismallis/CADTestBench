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
        outer_radius = 20.0   # outer radius of the annulus
        inner_radius = 10.0   # inner radius (hole)
        height = 5.0          # extrusion height
    
        # Create the annulus by drawing outer circle, then cutting inner circle
        result = (
            cq.Workplane("XY")
            .circle(outer_radius)   # outer circle
            .circle(inner_radius)   # inner circle (creates a hole when extruded)
            .extrude(height)        # extrude the annular region
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
