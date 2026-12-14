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
        # ---- Parameters (units as given) ----
        base_len = 0.5
        base_wid = 0.75
        step_len = 0.5
        step_wid = 0.35
        h1 = 0.15
        h2 = 0.15
        hole_d = 0.2
    
        # Place the "upper" rectangle at one end of the base along +Y
        # (same length in X, reduced width in Y)
        step_center_y = (base_wid / 2) - (step_wid / 2)  # flush with +Y edge
    
        # ---- Build geometry ----
        result = (
            cq.Workplane("XY")
            # base block
            .rect(base_len, base_wid)
            .extrude(h1)
            # upper step on top, shifted to one end
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, step_center_y)
            .rect(step_len, step_wid)
            .extrude(h2)
            # hole through center of upper block, thru all material
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, step_center_y)
            .hole(hole_d)
        )
    
        # ---- Center model's geometric (bounding box) center at origin ----
        bb = result.val().BoundingBox()
        cx = (bb.xmin + bb.xmax) / 2.0
        cy = (bb.ymin + bb.ymax) / 2.0
        cz = (bb.zmin + bb.zmax) / 2.0
        result = result.translate((-cx, -cy, -cz))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00998843/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00998843/gpt_generated.step')
