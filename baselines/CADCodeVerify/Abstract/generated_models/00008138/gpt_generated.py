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
        inner_radius = 10    # mm, medium size
        wall_thickness = 2   # mm, reasonable wall
        length = 200         # mm, very long
    
        outer_radius = inner_radius + wall_thickness
    
        # Outer cylinder
        outer = cq.Workplane("XY").cylinder(length, outer_radius)
    
        # Inner cylinder (to subtract)
        inner = cq.Workplane("XY").cylinder(length + 2, inner_radius)  # +2 to ensure clean cut
    
        # Hollow cylinder
        hollow_cylinder = outer.cut(inner)
    
        return hollow_cylinder
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00008138/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00008138/gpt_generated.step')
