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
        # Create rectangle and extrude it
        result = (
            cq.Workplane("XY")
            .rect(0.42, 0.75)  # Create rectangle with given dimensions
            .extrude(0.015)    # Extrude to specified height
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
