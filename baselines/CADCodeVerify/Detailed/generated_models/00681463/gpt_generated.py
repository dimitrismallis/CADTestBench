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
        length = 1.5
        width = 0.004152
        height = 0.720946
        requested_fillet_radius = 0.077855
    
        # The fillet radius must be less than half the width to avoid geometry errors
        max_fillet = (width / 2) - 1e-5
        fillet_radius = min(requested_fillet_radius, max_fillet)
    
        # Create the box
        result = (
            cq.Workplane("XY")
            .box(length, width, height)
            # Select only the two long vertical edges along the length (X axis)
            .edges("|X")
            .fillet(fillet_radius)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00681463/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00681463/gpt_generated.step')
