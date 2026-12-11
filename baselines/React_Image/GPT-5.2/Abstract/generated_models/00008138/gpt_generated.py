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
        # Parameters (mm)
        height = 300.0          # very long
        outer_radius = 25.0
        inner_radius = 15.0     # medium-sized inner radius
        assert inner_radius < outer_radius
    
        outer = cq.Workplane("XY").cylinder(height, outer_radius)
        inner = cq.Workplane("XY").cylinder(height + 2.0, inner_radius)  # slightly longer for clean cut
        tube = outer.cut(inner)
    
        return tube
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00008138/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00008138/gpt_generated.step')
