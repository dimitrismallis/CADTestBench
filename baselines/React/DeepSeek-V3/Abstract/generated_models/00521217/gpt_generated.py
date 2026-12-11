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
        # Parameters for the large cylinder
        large_diameter = 20
        large_height = 10
    
        # Create large cylinder
        large_cyl = cq.Workplane("XY").circle(large_diameter/2).extrude(large_height)
    
        # Parameters for small cylinder (half diameter, five times length)
        small_diameter = large_diameter / 2
        small_height = large_height * 5
    
        # Create small cylinder starting at bottom of large cylinder
        # Position it so it starts at z=0 and extends downward
        small_cyl = (cq.Workplane("XY")
                     .workplane(offset=-large_height)  # Start at bottom of large cylinder
                     .circle(small_diameter/2)
                     .extrude(-small_height))  # Extrude downward
    
        # Combine both cylinders
        final_result = large_cyl.union(small_cyl)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00521217/gpt_generated.stl')
