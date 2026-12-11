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
        big_radius = 20
        big_height = 10
        small_radius = 16
        small_height = 8
    
        # Create the big base cylinder
        result = (
            cq.Workplane("XY")
            .circle(big_radius)
            .extrude(big_height)
        )
    
        # Create the smaller cylinder on top
        result = (
            result
            .faces(">Z").workplane()
            .circle(small_radius)
            .extrude(small_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00004935/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00004935/gpt_generated.step')
