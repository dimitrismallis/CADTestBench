import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create cylinder with diameter 1.27949 (converted to radius)
        cylinder = cq.Workplane("XY").cylinder(height=1, radius=1.27949/2)
    
        # Create rectangular cutout in center
        result = (
            cylinder
            .faces(">Z")  # Select top face
            .workplane()  # Create workplane on top face
            .rect(0.787604, 0.506095)  # Create centered rectangle
            .cutThruAll()  # Cut through entire cylinder
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
