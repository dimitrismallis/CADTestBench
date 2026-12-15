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
        diameter = 1.5
        radius = diameter / 2.0
        height = 0.440903
    
        # Cylinder axis aligned with X using direct=(1,0,0)
        result = cq.Workplane("XY").cylinder(height=height, radius=radius, direct=(1, 0, 0))
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00670106/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00670106/gpt_generated.step')
