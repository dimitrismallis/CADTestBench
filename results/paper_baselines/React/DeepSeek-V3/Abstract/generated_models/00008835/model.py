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
        # Create a square and extrude it
        result = (
            cq.Workplane("XY")  # Start on XY plane
            .rect(10, 10)       # Create 10mm x 10mm square
            .extrude(50)        # Extrude 50mm in Z direction
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
