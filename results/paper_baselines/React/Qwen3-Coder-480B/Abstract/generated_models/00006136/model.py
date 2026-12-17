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
        # Create a right triangle with legs of 10mm each
        triangle = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(10, 0)
            .lineTo(0, 10)
            .close()
            .extrude(5)  # Extrude 5mm along Z-axis
        )
    
        return triangle
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
