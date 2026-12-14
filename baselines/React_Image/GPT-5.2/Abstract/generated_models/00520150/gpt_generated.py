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
        outer_len = 60.0   # overall X length
        outer_wid = 60.0   # overall Y width
        thickness = 15.0   # arm thickness (legs of the L)
        height = 20.0      # extrusion height in Z
    
        # Build an L by cutting an inner square from the top-right corner
        # Outer rectangle spans: x=[-30,30], y=[-30,30]
        # Inner cut spans: x=[-30+15,30], y=[-30+15,30] (i.e., top-right square)
        l_shape = (
            cq.Workplane("XY")
            .rect(outer_len, outer_wid)
            .extrude(height)
            .faces(">Z")
            .workplane()
            .center(thickness / 2, thickness / 2)  # shift cut so it removes top-right area
            .rect(outer_len - thickness, outer_wid - thickness)
            .cutBlind(-height)
        )
    
        return l_shape
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00520150/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00520150/gpt_generated.step')
