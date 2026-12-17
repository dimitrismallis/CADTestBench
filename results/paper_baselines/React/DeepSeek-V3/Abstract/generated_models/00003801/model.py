import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create an annulus by drawing two concentric circles and extruding
        result = (
            cq.Workplane("XY")
            .circle(10)  # Outer radius 10mm
            .circle(5)   # Inner radius 5mm (creates cut)
            .extrude(2)  # Extrude 2mm tall
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
