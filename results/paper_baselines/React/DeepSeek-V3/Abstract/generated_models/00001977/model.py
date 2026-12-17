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
        # Create a triangle (3-sided polygon) with diameter 20mm
        # Then extrude it 10mm to make a triangular prism
        result = (
            cq.Workplane("XY")
            .polygon(3, 20)  # 3 sides, diameter 20mm
            .extrude(10)     # Extrude 10mm in Z direction
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
