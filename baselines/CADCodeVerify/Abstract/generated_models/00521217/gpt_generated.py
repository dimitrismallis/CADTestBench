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
        large_diameter = 40
        large_height = 20
    
        small_diameter = large_diameter / 2
        small_height = large_height * 5
    
        # Create the large cylinder
        large_cyl = cq.Workplane("XY").circle(large_diameter / 2).extrude(large_height)
    
        # Create the small, longer cylinder on the bottom
        # Position: center at (0,0), bottom face at -(small_height), so its top face is flush with the bottom of the large cylinder
        small_cyl = (
            cq.Workplane("XY", origin=(0, 0, -small_height))
            .circle(small_diameter / 2)
            .extrude(small_height)
        )
    
        # Combine both cylinders
        result = large_cyl.union(small_cyl)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00521217/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00521217/gpt_generated.step')
