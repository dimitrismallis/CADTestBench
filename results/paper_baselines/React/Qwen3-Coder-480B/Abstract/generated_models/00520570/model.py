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
        # Define trapezoid dimensions
        base_width = 50  # Bottom base width
        top_width = 30   # Top base width
        height_2d = 20   # Height of the trapezoid
        thickness = 10   # Extrusion thickness
    
        # Create the trapezoid in 2D
        trapezoid = (
            cq.Workplane("XY")
            .moveTo(-base_width/2, 0)  # Start at bottom left corner
            .lineTo(base_width/2, 0)   # Bottom base
            .lineTo(top_width/2, height_2d)  # Right side
            .lineTo(-top_width/2, height_2d)  # Top base
            .close()  # Left side and close the shape
            .extrude(thickness)  # Extrude to create 3D solid
        )
    
        return trapezoid
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
