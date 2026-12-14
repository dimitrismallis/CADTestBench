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
        # Dimensions (units as provided)
        length = 1.5
        width = 0.004152
        height = 0.720946
        requested_fillet_r = 0.077855
    
        # Base solid
        result = cq.Workplane("XY").box(length, width, height, centered=True)
    
        # Fillet feasibility:
        # For edges running along X, the limiting cross-section is in Y-Z.
        # A fillet cannot exceed ~ half the minimum of (width, height).
        max_r = 0.499 * min(width, height)  # small margin for robustness
        fillet_r = min(requested_fillet_r, max_r)
    
        # Apply fillet to edges along the length (parallel to X axis)
        if fillet_r > 0:
            result = result.edges("|X").fillet(fillet_r)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00681463/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00681463/gpt_generated.step')
