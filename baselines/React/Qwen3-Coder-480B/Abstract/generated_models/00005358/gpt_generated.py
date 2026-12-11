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
        # Create a ring with outer diameter 20mm, inner diameter 10mm, and height 5mm
        outer_diameter = 20
        inner_diameter = 10
        height = 5
    
        # Create the outer cylinder
        ring = cq.Workplane("XY").cylinder(height, outer_diameter/2)
    
        # Create the inner cylinder to be removed
        inner_cylinder = cq.Workplane("XY").cylinder(height, inner_diameter/2)
    
        # Cut out the inner cylinder to create the ring shape
        ring = ring.cut(inner_cylinder)
    
        return ring
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00005358/gpt_generated.stl')
