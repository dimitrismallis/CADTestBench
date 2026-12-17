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
        # Create a regular octagon (8 sides) and extrude it
        # polygon(nSides, diameter) - diameter is the circumscribed circle diameter
        result = (
            cq.Workplane("XY")
            .polygon(8, 40)   # 8-sided polygon with 40mm diameter
            .extrude(10)      # extrude 10mm in Z direction
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
