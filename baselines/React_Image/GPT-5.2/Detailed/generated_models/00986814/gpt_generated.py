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
        base_len = 0.75   # along Y
        base_wid = 0.25   # along X
        base_h   = 0.02   # along Z
    
        cyl_d = 0.07
        cyl_r = cyl_d / 2.0
        cyl_h = 0.04
    
        # Place cylinders on one end (near +Y edge), next to each other along X
        end_margin = 0.08                 # distance from the +Y edge to cylinder centers
        x_spacing = cyl_d * 1.15           # center-to-center spacing so they are clearly adjacent
        y_pos = base_len / 2.0 - end_margin
        x_pos = x_spacing / 2.0
    
        # --- Model ---
        base = cq.Workplane("XY").rect(base_wid, base_len).extrude(base_h)
    
        result = (
            base
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(-x_pos, y_pos), (x_pos, y_pos)])
            .circle(cyl_r)
            .extrude(cyl_h)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00986814/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00986814/gpt_generated.step')
