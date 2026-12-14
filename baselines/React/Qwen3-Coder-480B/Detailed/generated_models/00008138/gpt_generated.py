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
        height = 0.75
        outer_diameter = 0.07812
        inner_diameter = 0.046741
    
        # Calculate radii
        outer_radius = outer_diameter / 2
        inner_radius = inner_diameter / 2
    
        # Create the outer cylinder with bottom at origin
        outer_cylinder = cq.Workplane("XY").cylinder(height, outer_radius, centered=False)
    
        # Create the inner cylinder to subtract with same positioning
        inner_cylinder = cq.Workplane("XY").cylinder(height, inner_radius, centered=False)
    
        # Subtract inner cylinder from outer cylinder to create hollow cylinder
        hollow_cylinder = outer_cylinder.cut(inner_cylinder)
    
        # Translate to center vertically (move by -half height along Z-axis to center at origin)
        result = hollow_cylinder.translate((0, 0, -height/2))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00008138/gpt_generated.stl')
