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
        outer_radius = 10
        height = 30
        wall_thickness = 2
        inner_radius = outer_radius - wall_thickness
    
        # Outer cylinder
        outer_cyl = cq.Workplane("XY").cylinder(height, outer_radius)
    
        # Inner cylinder (to be subtracted)
        inner_cyl = cq.Workplane("XY").cylinder(height, inner_radius)
    
        # Cut inner cylinder to make it hollow
        result = outer_cyl.cut(inner_cyl)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00004495/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00004495/gpt_generated.step')
