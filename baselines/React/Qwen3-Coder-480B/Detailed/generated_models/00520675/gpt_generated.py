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
        # Create cylinder with height 0.6 and diameter 1.5 (radius 0.75)
        # By default, cylinder is centered at origin, extending from -0.3 to +0.3 in Z
        cylinder = cq.Workplane("XY").cylinder(0.6, 0.75)
    
        # Shell the top face inward by 0.075 units
        # Select the top face (facing +Z direction) and shell
        shelled_cylinder = cylinder.faces("+Z").shell(0.075)
    
        # Translate so that the base is at the origin
        # Base of cylinder is at z = -0.3, so we need to translate up by 0.3
        final_result = shelled_cylinder.translate((0, 0, 0.3))
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00520675/gpt_generated.stl')
