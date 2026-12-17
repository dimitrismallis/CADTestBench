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
        # Create horizontal hollow cylinder directly on YZ plane (X-axis direction)
        cylinder = (
            cq.Workplane("YZ")
            .cylinder(height=1.5, radius=0.375)
            .faces(">X")
            .workplane()
            .hole(0.3125)
        )
        return cylinder
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
