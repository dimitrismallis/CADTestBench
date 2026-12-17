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
        length = 60.0   # rectangle length (X)
        width = 40.0    # rectangle width (Y)
        thickness = 4.0 # plate thickness (Z)
        hole_d = 4.0    # hole diameter
        margin = 6.0    # distance from each edge to hole center
    
        # Create the plate
        plate = (
            cq.Workplane("XY")
            .box(length, width, thickness)
        )
    
        # Add four holes near the corners
        result = (
            plate
            .faces(">Z").workplane()
            .rect(length - 2*margin, width - 2*margin, forConstruction=True)
            .vertices()
            .hole(hole_d)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
