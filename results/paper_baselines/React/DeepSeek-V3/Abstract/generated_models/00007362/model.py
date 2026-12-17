import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create an exaggerated rectangular prism: 
        # - Very long (300mm length)
        # - Wide (40mm width) 
        # - Short (3mm height)
        # With filleted edges for a finished look
        box = (
            cq.Workplane("XY")
            .box(300, 40, 3)
            .edges("|Z")  # Select all vertical edges
            .fillet(1)    # Add 1mm fillet to soften edges
        )
        return box
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
