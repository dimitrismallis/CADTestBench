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
        # Create the rectangular box
        result = (
            cq.Workplane("XY")
            .rect(0.75, 0.4)
            .extrude(0.2375)
            .faces(">Z")
            .workplane()
            .hole(0.11875)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
