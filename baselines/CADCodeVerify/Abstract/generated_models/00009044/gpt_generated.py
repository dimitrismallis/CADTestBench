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
        large_diameter = 100.0  # very large diameter
        short_height = 10.0     # short height
        small_hole_diameter = 10.0  # small central cutout
    
        # Create the large, short cylinder
        result = (
            cq.Workplane("XY")
            .cylinder(short_height, large_diameter / 2)
            .faces(">Z").workplane()
            .hole(small_hole_diameter)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00009044/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00009044/gpt_generated.step')
