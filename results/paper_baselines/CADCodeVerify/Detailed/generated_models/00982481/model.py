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
        cyl_height = 0.681818
        cyl_diameter = 0.681818
        top_cyl_diameter = 1.5
        top_cyl_height = 0.252273
    
        # Base cylinder
        result = (
            cq.Workplane("XY")
            .circle(cyl_diameter / 2)
            .extrude(cyl_height)
        )
    
        # Extrude larger circle at the top
        result = (
            result
            .faces(">Z").workplane()
            .circle(top_cyl_diameter / 2)
            .extrude(top_cyl_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
