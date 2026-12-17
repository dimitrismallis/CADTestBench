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
        # Create base square
        result = (
            cq.Workplane("XY")
            .rect(1.5, 1.5)  # 1.5x1.5 square
            .extrude(0.1125)  # Extrude to height 0.1125
            .faces(">Z")  # Select top face
            .workplane()  # Create workplane on top face
            .hole(0.15)  # Add 0.15 diameter hole
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
