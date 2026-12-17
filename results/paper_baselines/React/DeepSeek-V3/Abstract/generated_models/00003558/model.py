import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create a rectangular prism (box) with dimensions 10x20x5 mm
        box = cq.Workplane("XY").box(10, 20, 5)
        return box
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
