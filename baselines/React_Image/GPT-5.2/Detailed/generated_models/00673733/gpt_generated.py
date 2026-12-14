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
        width = 0.75
        # Interpreting the given value as radius (to achieve the requested crescent cut)
        r = 0.249945
        z_offset = 0.125404
    
        s1 = cq.Workplane("XZ").cylinder(height=width, radius=r, direct=(0, 1, 0)).val()
        s2 = (
            cq.Workplane("XZ")
            .cylinder(height=width, radius=r, direct=(0, 1, 0))
            .translate((0, 0, z_offset))
            .val()
        )
    
        crescent_solid = s1.cut(s2)
    
        # Translate by half the width in the negative Y direction
        result = cq.Workplane("XY").newObject([crescent_solid]).translate((0, -width / 2.0, 0))
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00673733/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00673733/gpt_generated.step')
