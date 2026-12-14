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
        height = 1.5
        outer_d = 0.75
        inner_d = 0.3125
    
        # Create outer cylinder (vertical)
        outer = cq.Workplane("XY").cylinder(height, outer_d / 2)
    
        # Cut inner hole
        inner = cq.Workplane("XY").cylinder(height + 2, inner_d / 2)  # slightly longer to ensure through cut
    
        tube = outer.cut(inner)
    
        # Rotate to horizontal (along X axis)
        tube = tube.rotate((0,0,0), (0,1,0), 90)
    
        return tube
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00004596/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00004596/gpt_generated.step')
