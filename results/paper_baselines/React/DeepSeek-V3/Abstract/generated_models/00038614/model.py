import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create square frame using single extrude operation
        frame = (
            cq.Workplane("XY")
            .rect(50, 50)      # Outer square
            .rect(40, 40)      # Inner square (will be subtracted)
            .extrude(5)        # Extrude with automatic subtraction
        )
        return frame
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
