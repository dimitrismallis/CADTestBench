import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create a hexagonal prism
        hex_prism = (
            cq.Workplane("XY")
            .polygon(nSides=6, diameter=1.5)  # diameter = side length for regular hexagon
            .extrude(0.016238)  # extrude to specified height
        )
        return hex_prism
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
