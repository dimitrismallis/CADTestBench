import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create the main cylinder
        cylinder = (
            cq.Workplane("XY")
            .cylinder(height=0.48649, radius=0.75)
        )
    
        # Add the central through-hole
        result = (
            cylinder.faces(">Z")
            .workplane()
            .hole(0.243243243243244)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
