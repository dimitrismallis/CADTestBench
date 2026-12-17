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
        # Define dimensions
        length = 0.058594
        width = 0.75
        height = 0.216797
        fillet_radius = max(0.01, (height - 0.1875) * 0.8)  # Reduced radius for reliability
    
        # Create base rectangle with filleted corners before extrusion
        result = (
            cq.Workplane("XY")
            .rect(length, width)
            .vertices(">Y")  # Select vertices on the +Y side
            .fillet(fillet_radius)  # Fillet in 2D
            .extrude(height)  # Then extrude
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
