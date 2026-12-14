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
        h1 = 0.248985
        d1 = 0.192096
    
        h2 = 0.220645
        d2 = 0.13302
    
        h3 = 0.070261
        d3 = 0.250707
    
        cut_d = 0.098666
        total_height = h1 + h2 + h3
    
        # First cylinder (bottom)
        cyl1 = cq.Workplane("XY").cylinder(h1, d1/2)
    
        # Second cylinder (middle), placed on top of first
        cyl2 = cq.Workplane("XY", origin=(0,0,h1)).cylinder(h2, d2/2)
    
        # Third cylinder (top), placed on top of second
        cyl3 = cq.Workplane("XY", origin=(0,0,h1+h2)).cylinder(h3, d3/2)
    
        # Combine all cylinders
        assembly = cyl1.union(cyl2).union(cyl3)
    
        # Cut-out: through-hole along Z axis, centered
        cut = cq.Workplane("XY").cylinder(total_height, cut_d/2)
    
        # Subtract the cut-out
        final_result = assembly.cut(cut)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00003763/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00003763/gpt_generated.step')
