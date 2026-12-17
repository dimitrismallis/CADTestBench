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
        rect_width = 40
        rect_height = 20
        thickness = 5
        hole_diameter = 8
    
        # Create rectangle sketch and extrude
        result = (
            cq.Workplane("XY")
            .rect(rect_width, rect_height)
            .extrude(thickness)
        )
    
        # Add centered circular hole
        result = (
            result
            .faces(">Z")
            .workplane()
            .hole(hole_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
