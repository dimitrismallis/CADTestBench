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
        height = 0.75
        outer_diameter = 0.85714
        inner_diameter = 0.535714
    
        # Create outer cylinder
        outer_cylinder = cq.Workplane("XY").cylinder(height, outer_diameter/2)
    
        # Create inner cylinder to cut out
        inner_cylinder = cq.Workplane("XY").cylinder(height, inner_diameter/2)
    
        # Cut inner cylinder from outer cylinder to create hollow structure
        hollow_cylinder = outer_cylinder.cut(inner_cylinder)
    
        return hollow_cylinder
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00004495/gpt_generated.stl')
