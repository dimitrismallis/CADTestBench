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
        length = 0.70588
        width = 0.40809
        height = 0.22059
        fillet_radius = 0.08
    
        # Create centered box
        box = (
            cq.Workplane("XY")
            .box(length, width, height)
            # Fillet only the vertical edges (parallel to Z)
            .edges("|Z")
            .fillet(fillet_radius)
            # Move the box up so its base is at z=0 (base centered at origin)
            .translate((0, 0, height / 2))
        )
        return box
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00004154/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00004154/gpt_generated.step')
