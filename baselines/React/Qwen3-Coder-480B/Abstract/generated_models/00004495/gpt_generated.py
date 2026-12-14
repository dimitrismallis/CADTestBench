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
        # Parameters for the hollow cylinder
        outer_radius = 10.0
        inner_radius = 7.0
        height = 20.0
    
        # Create the outer cylinder
        outer_cylinder = cq.Workplane("XY").cylinder(height, outer_radius)
    
        # Create the inner cylinder to be removed
        inner_cylinder = cq.Workplane("XY").cylinder(height, inner_radius)
    
        # Subtract the inner cylinder from the outer cylinder to make it hollow
        hollow_cylinder = outer_cylinder.cut(inner_cylinder)
    
        return hollow_cylinder
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00004495/gpt_generated.stl')
