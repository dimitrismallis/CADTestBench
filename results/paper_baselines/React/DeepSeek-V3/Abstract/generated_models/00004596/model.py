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
        # Create a hollow cylinder with pronounced hollow section
        outer_radius = 10
        inner_radius = 5  # More pronounced hollow section
        length = 50
    
        # Create outer cylinder and cut inner cylinder
        hollow_cylinder = (
            cq.Workplane("XY")
            .cylinder(length, outer_radius)
            .faces(">Z")
            .workplane()
            .circle(inner_radius)
            .cutThruAll()  # Clean cut through entire length
        )
    
        return hollow_cylinder
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
