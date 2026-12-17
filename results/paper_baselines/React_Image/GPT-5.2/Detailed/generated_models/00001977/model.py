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
        base = 0.20312
        height = 0.20312
        extrude_h = 0.75
    
        tri = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(base, 0)
            .lineTo(0, height)
            .close()
            .extrude(extrude_h)
        )
    
        # Rotate -90 degrees about the global Y axis (through origin)
        result = tri.rotate((0, 0, 0), (0, 1, 0), -90)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
