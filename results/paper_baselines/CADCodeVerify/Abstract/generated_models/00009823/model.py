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
        hex_diameter = 20  # distance across flats
        thickness = 2      # extrusion thickness in mm
    
        # Create flat hexagon on XY plane and extrude to make it 3D
        result = (
            cq.Workplane("XY")
            .polygon(6, hex_diameter)
            .extrude(thickness)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
