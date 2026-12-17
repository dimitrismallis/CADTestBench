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
        diameter = 0.955953
        width = 0.295686
        trap_base = 0.163062
        trap_top = 0.163062  # Isosceles, so same as base
        trap_height = diameter - 0.698688
    
        # Circle center at (0,0)
        circle_radius = diameter / 2
        trap_y_center = circle_radius - (trap_height / 2)
    
        # Create the main cylinder
        cyl = cq.Workplane("XY").circle(circle_radius).extrude(width)
    
        # Create the rectangle (trapezium with equal bases) to cut out
        # Rectangle center at (0, trap_y_center)
        cutout = (
            cq.Workplane("XY")
            .center(0, trap_y_center)
            .rect(trap_base, trap_height)
            .extrude(width + 1)  # Ensure it fully cuts through
        )
    
        # Cut the rectangle from the cylinder
        result = cyl.cut(cutout)
    
        # Translate as specified
        result = result.translate((0, width / 2, -0.272116))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
