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
        # Create hexagon with side length 1.47802
        hexagon = (
            cq.Workplane("XY")
            .polygon(6, 1.47802)  # 6 sides with given side length
            .extrude(0.5)  # Extrude to height 0.5 units
        )
    
        # Create cylinder on top of hexagon
        result = (
            hexagon.faces(">Z")  # Select top face
            .workplane()  # Create workplane on top face
            .circle(0.6)  # Radius = diameter/2 = 1.2/2 = 0.6
            .extrude(0.25)  # Extrude to half height of hexagon (0.25 units)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00980651/gpt_generated.stl')
