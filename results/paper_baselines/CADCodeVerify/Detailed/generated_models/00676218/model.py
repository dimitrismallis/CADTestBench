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
        base_size = 1.5
        height = 0.023438
        margin = 0.05625
        top_size = base_size - 2 * margin
    
        # Base square
        base = (
            cq.Workplane("XY")
            .rect(base_size, base_size)
            .extrude(height)
        )
    
        # Top, smaller square
        top = (
            cq.Workplane("XY", origin=(0, 0, height))
            .rect(top_size, top_size)
            .extrude(height)
        )
    
        # Combine both
        result = base.add(top)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
