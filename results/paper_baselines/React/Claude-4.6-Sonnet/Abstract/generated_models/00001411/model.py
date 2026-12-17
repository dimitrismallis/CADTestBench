import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create a very long cylinder: radius=10mm, height=500mm
        result = cq.Workplane("XY").cylinder(height=500, radius=10)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
