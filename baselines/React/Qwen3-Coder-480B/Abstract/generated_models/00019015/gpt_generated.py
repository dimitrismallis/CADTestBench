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
        # Create a short cylinder with large diameter
        cylinder_diameter = 50
        cylinder_height = 10
        cylinder = cq.Workplane("XY").cylinder(cylinder_height, cylinder_diameter/2)
    
        # Create a short, narrow, and slightly longer rectangular prism
        prism_length = 60  # Slightly longer than cylinder diameter
        prism_width = 5    # Narrow
        prism_height = 5   # Short
    
        # Position the prism horizontally on top of the cylinder
        # Create it along the X-axis so it's already horizontal
        prism = (
            cq.Workplane("XY")
            .box(prism_length, prism_width, prism_height)
            .translate((0, 0, cylinder_height/2 + prism_height/2))
        )
    
        # Combine both objects
        result = cylinder.add(prism)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00019015/gpt_generated.stl')
