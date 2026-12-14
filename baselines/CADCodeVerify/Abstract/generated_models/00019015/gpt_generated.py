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
        cyl_diameter = 40
        cyl_height = 8
        prism_length = cyl_diameter + 8  # slightly longer than cylinder
        prism_width = 6                  # narrow
        prism_height = 5                 # short
    
        # Create cylinder
        cyl = cq.Workplane("XY").cylinder(cyl_height, cyl_diameter / 2)
    
        # Create prism, centered horizontally, sitting on top of cylinder
        # Place the prism so its bottom face is flush with the top of the cylinder
        prism = (
            cq.Workplane("XY")
            .box(prism_length, prism_width, prism_height, centered=(True, True, False))
            .translate((0, 0, cyl_height))
        )
    
        # Combine both
        result = cyl.union(prism)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00019015/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00019015/gpt_generated.step')
