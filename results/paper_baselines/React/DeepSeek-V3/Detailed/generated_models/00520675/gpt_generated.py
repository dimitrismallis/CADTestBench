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
        cylinder = cq.Workplane("XY").cylinder(0.6, 1.5/2)
    
        # Shell the top face inward by 0.075 units
        cylinder = cylinder.faces(">Z").shell(0.075)
    
        # Translate cylinder up by half its height to position base at origin
        cylinder = cylinder.translate((0, 0, 0.3))
    
        return cylinder
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00520675/gpt_generated.stl')
