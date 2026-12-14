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
        base_w = 60.0      # X size
        base_d = 30.0      # Y size
        base_h = 4.0       # Z
    
        step_inset_lr = 4.0            # shrink only left/right sides (X) by this each side
        second_h = 3.0
    
        trap_h2d = 10.0                # trapezoid height in 2D sketch (along Y)
        trap_extrude = 4.0             # trapezoid thickness in Z
        trap_top_extra = 6.0           # make top base wider than second rectangle by this total
    
        second_w = base_w - 2.0 * step_inset_lr
        second_d = base_d  # unchanged depth (only left/right shrink)
    
        trap_bottom_w = second_w
        trap_top_w = second_w + trap_top_extra
    
        # --- Build ---
        result = (
            cq.Workplane("XY")
            # 1) Base rectangle
            .rect(base_w, base_d)
            .extrude(base_h)
    
            # 2) Second rectangle on top (shrink only in X)
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(second_w, second_d)
            .extrude(second_h)
    
            # 3) Vertically opposite isosceles trapezoid on top:
            #    longer base at +Y (top of sketch), shorter base at -Y.
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .moveTo(-trap_bottom_w/2.0, -trap_h2d/2.0)
            .lineTo( trap_bottom_w/2.0, -trap_h2d/2.0)
            .lineTo( trap_top_w/2.0,     trap_h2d/2.0)
            .lineTo(-trap_top_w/2.0,     trap_h2d/2.0)
            .close()
            .extrude(trap_extrude)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00009843/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00009843/gpt_generated.step')
