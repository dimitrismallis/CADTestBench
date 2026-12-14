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
        length = 100.0      # Length of the cylinder
        outer_radius = 5.0  # Outer radius
        inner_radius = 2.0  # Inner (hollow) radius
    
        # Outer cylinder
        outer = cq.Workplane("XY").cylinder(length, outer_radius)
    
        # Inner cylinder (to cut out)
        inner = cq.Workplane("XY").cylinder(length + 2, inner_radius)  # slightly longer to ensure through cut
    
        # Hollow cylinder by subtraction
        hollow_cylinder = outer.cut(inner)
    
        return hollow_cylinder
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00004596/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00004596/gpt_generated.step')
