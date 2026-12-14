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
        # Parameters (mm)
        square_size = 40.0      # side length of square
        extrude_h = 15.0        # extrusion height
    
        r = square_size / 2.0   # semicircle radius (diameter matches square width)
    
        # Build profile:
        # Square spans x,y = [-r, r], with top edge at y = +r
        # Semicircle centered at (0, +r) with radius r, keeping only the upper half.
        profile = (
            cq.Workplane("XY")
            .rect(square_size, square_size)                 # square
            .moveTo(-r, r)                                  # left end of top edge
            .threePointArc((0, r + r), (r, r))              # arc to right end, bulging upward
            .close()                                        # ensure closed outer wire
        )
    
        result = profile.extrude(extrude_h)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00984488/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00984488/gpt_generated.step')
