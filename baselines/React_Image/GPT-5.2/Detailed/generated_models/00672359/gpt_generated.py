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
        s = 0.32592
        t = 0.023387
    
        # One closed outline: square with a right triangle attached to its top edge.
        # Use the square top edge as one triangle leg (length s),
        # and extend upward from the top-left corner by s for the other leg.
        pts = [
            (-s/2, -s/2),   # bottom-left
            ( s/2, -s/2),   # bottom-right
            ( s/2,  s/2),   # top-right (also triangle corner)
            (-s/2,  s/2 + s), # triangle apex above top-left by s
            (-s/2,  s/2),   # top-left
        ]
    
        profile = cq.Workplane("XY").polyline(pts).close()
    
        final_result = profile.extrude(t)
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00672359/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00672359/gpt_generated.step')
