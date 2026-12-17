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
        # Parameters
        length = 60.0
        width_base = 40.0
        width_top = 30.0  # slightly smaller width
        height = 15.0
    
        # Base rectangle
        base = cq.Workplane("XY").rect(length, width_base).extrude(height)
    
        # Top rectangle (same length, smaller width), placed on top and centered
        top = (
            cq.Workplane("XY", origin=(0, 0, height))
            .rect(length, width_top)
            .extrude(height)
        )
    
        # Combine both tiers
        result = base.add(top)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
