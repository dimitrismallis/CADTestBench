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
        height = 0.75
        outer_d = 0.85714
        inner_d = 0.535714
    
        # Create outer cylinder
        result = (
            cq.Workplane("XY")
            .cylinder(height, outer_d / 2)
            # Cut inner hole
            .faces(">Z").workplane()
            .hole(inner_d)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
