import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create base rectangle and extrude it first
        result = cq.Workplane("XY").rect(0.75, 0.5).extrude(0.25)
    
        # Create square cutout positioned with top edge at center of top face
        # The square is 0.25 tall, so we offset it down by half its height (0.125)
        result = result.faces(">Z").workplane() \
                      .center(0, -0.125) \
                      .rect(0.25, 0.25) \
                      .cutThruAll()
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
