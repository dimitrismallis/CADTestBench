import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create a long, tall, narrow rectangular prism
        # Adjusted dimensions: length (X) = 100mm, height (Z) = 50mm, width (Y) = 10mm
        result = cq.Workplane("XY").box(100, 10, 50)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
