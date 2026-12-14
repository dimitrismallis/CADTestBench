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
        # --- Parameters (mm) ---
        outer_w = 120.0   # overall width in X
        outer_h = 60.0    # overall height in Y
        leg_t   = 10.0    # thickness of each leg
        length  = 300.0   # extrusion length along +Z
    
        # Base solid: outer rectangle extruded
        result = cq.Workplane("XY").rect(outer_w, outer_h).extrude(length)
    
        # Cut out the top-right corner to leave an L profile:
        # The removed rectangle has size (outer_w - leg_t) x (outer_h - leg_t)
        # and is positioned so its center is at:
        #   x = +leg_t/2, y = +leg_t/2 relative to the outer rectangle center.
        cut_w = outer_w - leg_t
        cut_h = outer_h - leg_t
    
        result = (
            result.faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .center(leg_t / 2.0, leg_t / 2.0)
            .rect(cut_w, cut_h)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00672291/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00672291/gpt_generated.step')
