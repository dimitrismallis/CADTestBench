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
        # Dimensions (units as given)
        side = 1.5
        height = 0.09375
    
        tri_bottom_leg = 1.125     # along bottom edge to the left from bottom-right corner
        tri_right_leg = 1.3125     # along right edge up from bottom-right corner
    
        # Base block (centered on origin in XY)
        base = cq.Workplane("XY").box(side, side, height, centered=(True, True, False))
    
        # Corner coordinates on the top face workplane (origin at center)
        x_right = side / 2.0
        y_bottom = -side / 2.0
    
        # Triangle points (right angle at bottom-right corner)
        p0 = (x_right, y_bottom)  # bottom-right corner
        p1 = (x_right - tri_bottom_leg, y_bottom)  # along bottom edge, left
        p2 = (x_right, y_bottom + tri_right_leg)   # along right edge, up
    
        # Cut the triangular prism out of the base
        result = (
            base
            .faces(">Z").workplane()
            .moveTo(*p0).lineTo(*p1).lineTo(*p2).close()
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00673788/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00673788/gpt_generated.step')
