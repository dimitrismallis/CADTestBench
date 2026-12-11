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
        # Dimensions (units as provided in the prompt)
        length = 0.375      # overall length (taken as the long diagonal of the rhombus)
        width  = 0.11438    # overall width  (taken as the short diagonal of the rhombus)
        height = 0.75       # extrusion height
    
        # Rhombus vertices for a diamond centered at origin:
        # (±length/2, 0) and (0, ±width/2)
        pts = [
            ( length / 2.0, 0.0),
            (0.0,  width / 2.0),
            (-length / 2.0, 0.0),
            (0.0, -width / 2.0),
        ]
    
        result = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(height)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00038438/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00038438/gpt_generated.step')
