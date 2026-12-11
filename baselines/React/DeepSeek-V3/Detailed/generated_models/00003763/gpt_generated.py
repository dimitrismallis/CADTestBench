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
        # Create the first cylinder (base)
        cyl1 = cq.Workplane("XY").cylinder(height=0.248985, radius=0.192096/2)
    
        # Create the second cylinder on top of the first
        cyl2 = cyl1.faces(">Z").workplane().cylinder(height=0.220645, radius=0.13302/2)
    
        # Create the third cylinder on top of the second
        cyl3 = cyl2.faces(">Z").workplane().cylinder(height=0.070261, radius=0.250707/2)
    
        # Combine all cylinders
        combined = cyl1.union(cyl2).union(cyl3)
    
        # Create the through-hole starting from bottom face
        result = combined.faces("<Z").workplane() \
            .circle(0.098666/2) \
            .cutThruAll()
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00003763/gpt_generated.stl')
