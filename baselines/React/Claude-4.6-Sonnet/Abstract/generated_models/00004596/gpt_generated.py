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
        outer_radius = 10.0   # outer radius in mm
        inner_radius = 3.0    # small inner radius in mm
        length = 100.0        # long cylinder height in mm
    
        # Create the outer cylinder
        outer = cq.Workplane("XY").cylinder(length, outer_radius)
    
        # Create the inner cylinder (to be subtracted)
        inner = cq.Workplane("XY").cylinder(length, inner_radius)
    
        # Subtract inner from outer to create hollow cylinder
        hollow_cylinder = outer.cut(inner)
    
        return hollow_cylinder
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00004596/gpt_generated.stl')
