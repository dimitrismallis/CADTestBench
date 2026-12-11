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
        # Parameters (units as given)
        base_len = 0.75
        step_inset = 0.25
        step_height = 0.5
        n_steps = 3
        extrude_h = 0.25
    
        # Derived lengths for each tier
        l1 = base_len
        l2 = base_len - step_inset
        l3 = base_len - 2 * step_inset
    
        # Build a single closed outline of the stepped profile.
        # Coordinate system: X = horizontal (length), Y = vertical (stacked step heights)
        # Base spans x=[0,l1], y=[0,0.5]
        # Second spans x=[0,l2], y=[0.5,1.0]
        # Third spans x=[0,l3], y=[1.0,1.5]
        profile = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(l1, 0)
            .lineTo(l1, step_height)                 # up to top of base
            .lineTo(l2, step_height)                 # back to face of 2nd step
            .lineTo(l2, 2 * step_height)             # up to top of 2nd
            .lineTo(l3, 2 * step_height)             # back to face of 3rd step
            .lineTo(l3, 3 * step_height)             # up to top of 3rd
            .lineTo(0, 3 * step_height)              # back to left edge
            .close()
        )
    
        solid = profile.extrude(extrude_h)
    
        # Final positioning
        solid = solid.translate((0.375, -0.25, -0.020659))
        return solid
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00682075/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00682075/gpt_generated.step')
