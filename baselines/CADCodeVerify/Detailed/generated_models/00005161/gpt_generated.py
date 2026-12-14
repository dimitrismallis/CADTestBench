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
        # Dimensions
        d1 = 0.38527      # diameter of first (top) cylinder
        h1 = 0.256849     # height of first cylinder
        d2 = 0.256849     # diameter of second (bottom) cylinder
        h2 = 0.493151     # height of second cylinder
    
        # Create the first cylinder (centered at origin, extends +Z)
        cyl1 = cq.Workplane("XY").cylinder(h1, d1/2)
    
        # Create the second cylinder, attached to the base of the first (extends -Z)
        cyl2 = cq.Workplane("XY", origin=(0,0,-h2/2)).cylinder(h2, d2/2)
    
        # Combine both cylinders
        result = cyl1.union(cyl2)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00005161/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00005161/gpt_generated.step')
