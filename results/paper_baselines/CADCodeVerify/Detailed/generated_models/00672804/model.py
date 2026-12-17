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
        # Create the base square and extrude
        base = (
            cq.Workplane("XY")
            .rect(1.5, 1.5)
            .extrude(0.1125)
        )
        # Add a small hole in the center
        result = (
            base
            .faces(">Z")
            .workplane()
            .hole(0.15)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
