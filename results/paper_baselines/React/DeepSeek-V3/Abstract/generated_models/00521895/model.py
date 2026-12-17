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
        # Create a rectangular box
        box = cq.Workplane("XY").rect(50, 30).extrude(20)
    
        # Create a through hole (hollow cylinder) in the center
        result = (box.faces(">Z")
                  .workplane()
                  .circle(10)  # Diameter of hollow cylinder
                  .cutThruAll()  # This already cuts through all material
                  )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
