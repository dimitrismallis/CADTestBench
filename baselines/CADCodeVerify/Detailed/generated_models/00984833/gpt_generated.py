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
        length = 0.475652
        width_base = 0.049547
        width_top = 0.198188
        height = 0.317101
    
        # Create the base rectangle and extrude
        base = (
            cq.Workplane("XY")
            .rect(length, width_base)
            .extrude(height)
        )
    
        # Create the top rectangle, centered, and extrude above the base
        top = (
            cq.Workplane("XY", origin=(0, 0, height))
            .rect(length, width_top)
            .extrude(height)
        )
    
        # Combine both tiers
        result = base.union(top)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00984833/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00984833/gpt_generated.step')
