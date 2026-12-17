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
        # Parameters
        base_length = 60
        base_width = 40
        base_height = 10
    
        top_length = 40
        top_width = 25
        top_height = 8
    
        # Create base rectangle and extrude
        result = (
            cq.Workplane("XY")
            .rect(base_length, base_width)
            .extrude(base_height)
        )
    
        # Create a new workplane on top face, centered, and extrude smaller rectangle
        result = (
            result
            .faces(">Z").workplane()
            .rect(top_length, top_width)
            .extrude(top_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
