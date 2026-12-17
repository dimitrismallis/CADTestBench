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
        # Rectangle: length=0.42, width=0.75, extrude by 0.015
        result = (
            cq.Workplane("XY")
            .rect(0.42, 0.75)
            .extrude(0.015)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
