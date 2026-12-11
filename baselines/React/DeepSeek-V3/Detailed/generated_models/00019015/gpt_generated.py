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
        # Create cylinder with given dimensions
        cylinder_height = 0.468766
        cylinder_diameter = 1.31858
        cylinder = cq.Workplane("XY").cylinder(cylinder_height, cylinder_diameter/2)
    
        # Create rectangular prism with given dimensions
        prism_length = 1.5
        prism_width = 0.1875
        prism_height = 0.075
    
        # Position prism on top of cylinder (centered)
        prism = (cq.Workplane("XY")
                 .box(prism_length, prism_width, prism_height)
                 .translate((0, 0, cylinder_height/2 + prism_height/2)))
    
        # Combine both objects
        final_result = cylinder.add(prism)
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00019015/gpt_generated.stl')
