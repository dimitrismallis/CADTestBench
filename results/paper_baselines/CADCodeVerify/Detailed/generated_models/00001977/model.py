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
        thickness = 0.75
    
        # Draw right triangle in XY plane
        result = (
            cq.Workplane("XY")
            .polyline([(0, 0), (base, 0), (0, height), (0, 0)])
            .close()
            .extrude(thickness)
            # Rotate -90 degrees about Y axis (from +Z to -X)
            .rotate((0, 0, 0), (0, 1, 0), -90)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
