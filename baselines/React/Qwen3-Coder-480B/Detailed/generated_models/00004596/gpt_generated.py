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
        outer_diameter = 0.75
        inner_diameter = 0.3125
        height = 1.5
    
        # Create outer cylinder (oriented along Z-axis by default)
        outer_cylinder = cq.Workplane("XY").cylinder(height, outer_diameter/2)
    
        # Create inner cylinder to subtract
        inner_cylinder = cq.Workplane("XY").cylinder(height, inner_diameter/2)
    
        # Subtract inner cylinder from outer cylinder to create hollow shape
        hollow_cylinder = outer_cylinder.cut(inner_cylinder)
    
        # Rotate to make it horizontal (rotate 90 degrees around Y-axis)
        horizontal_cylinder = hollow_cylinder.rotate((0, 0, 0), (0, 1, 0), -90)
    
        return horizontal_cylinder
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00004596/gpt_generated.stl')
