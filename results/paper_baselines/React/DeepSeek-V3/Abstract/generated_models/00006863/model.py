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
        # Create a rectangle sketch and extrude it
        result = (
            cq.Workplane("XY")  # Start on XY plane
            .rect(20, 10)       # Create 20x10mm rectangle
            .extrude(5)         # Extrude 5mm in Z direction
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
