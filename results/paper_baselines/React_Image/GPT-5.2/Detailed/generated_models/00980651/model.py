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
        side_len = 1.47802
        hex_height = 0.5
    
        cyl_d = 1.2
        cyl_h = hex_height / 2.0  # ensure cylinder height is half of hexagon height
    
        # For a regular hexagon: circumradius R == side length s
        # CadQuery polygon takes "diameter" which is 2*R
        hex_diameter = 2.0 * side_len
    
        result = (
            cq.Workplane("XY")
            .polygon(6, hex_diameter)
            .extrude(hex_height)
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(cyl_d / 2.0)
            .extrude(cyl_h)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
