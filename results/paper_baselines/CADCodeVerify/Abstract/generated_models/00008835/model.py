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
        # Create a 20x20mm square and extrude it 100mm
        result = (
            cq.Workplane("XY")
            .rect(20, 20)
            .extrude(100)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
