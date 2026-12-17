import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        width = 80.0
        height = 50.0
        thickness = 10.0
        corner_radius = 8.0
    
        # Use Sketch API to create a rounded rectangle profile, then extrude
        sketch = (
            cq.Sketch()
            .rect(width, height)
            .vertices()
            .fillet(corner_radius)
        )
    
        result = (
            cq.Workplane("XY")
            .placeSketch(sketch)
            .extrude(thickness)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
