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
        # Create a 0.25 x 0.25 square and extrude it to 0.5 units
        result = (
            cq.Workplane("XY")
            .rect(0.25, 0.25)
            .extrude(0.5)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
