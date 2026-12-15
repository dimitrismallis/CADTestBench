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
        # Define parameters
        cyl1_diameter = 50
        cyl1_height = 30
    
        cyl2_diameter = 30
        cyl2_height = 50
    
        # Create the first (big) cylinder centered at origin
        cyl1 = cq.Workplane("XY").cylinder(cyl1_height, cyl1_diameter/2)
    
        # Create the second cylinder (smaller diameter, taller)
        # Position it so its base is at the center of the first cylinder's base
        # First cylinder base is at z = -cyl1_height/2 = -15
        # Second cylinder base should be at z = -15
        # Second cylinder center should be at z = -15 + cyl2_height/2 = -15 + 25 = 10
        cyl2 = cq.Workplane("XY", origin=(0, 0, 10)).cylinder(cyl2_height, cyl2_diameter/2)
    
        # Union the two cylinders
        result = cyl1.union(cyl2)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00005161/gpt_generated.stl')
