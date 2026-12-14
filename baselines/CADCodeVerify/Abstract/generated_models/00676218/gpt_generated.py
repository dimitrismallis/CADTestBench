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
        base_size = 40
        top_size = 32
        height = 6
    
        # Base square
        base = (
            cq.Workplane("XY")
            .rect(base_size, base_size)
            .extrude(height)
        )
    
        # Top square, centered, placed on top of the base
        top = (
            cq.Workplane("XY", origin=(0, 0, height))
            .rect(top_size, top_size)
            .extrude(height)
        )
    
        # Combine both
        result = base.add(top)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00676218/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00676218/gpt_generated.step')
