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
        # --- Parameters (units as given) ---
        h = 0.6
        cyl_d = 1.498046
        cyl_r = cyl_d / 2.0
    
        hole_d = 0.748126
    
        channel_len = 0.188827                # along X (radial direction outward)
        channel_w = cyl_d / 2.0               # about half the cylinder diameter
        channel_h = h                         # same as cylinder height (depth)
    
        pad = 0.142454                        # gap between cylinder outer surface and channel inner face
    
        # --- Base cylinder + through hole ---
        base = (
            cq.Workplane("XY")
            .cylinder(h, cyl_r, centered=(True, True, False))  # sit on Z=0
            .faces(">Z").workplane()
            .hole(hole_d)  # through hole
        )
    
        # --- Channel block placement ---
        # Place a box on XY with same Z base (bottom at Z=0).
        # Its inner face should be at radius = cyl_r + pad.
        # Box is centered on its own origin, so its center X should be:
        # x_center = (cyl_r + pad) + channel_len/2
        x_center = cyl_r + pad + channel_len / 2.0
    
        channel = (
            cq.Workplane("XY")
            .center(x_center, 0)
            .box(channel_len, channel_w, channel_h, centered=(True, True, False))
        )
    
        result = base.union(channel)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00672309/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00672309/gpt_generated.step')
