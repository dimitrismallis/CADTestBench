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
        # Define the side length of the square
        side_length = 10  # mm
    
        # Create the square and extrude it to twice the side length
        result = (
            cq.Workplane("XY")
            .rect(side_length, side_length)  # Create square
            .extrude(2 * side_length)       # Extrude to twice the side length
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
