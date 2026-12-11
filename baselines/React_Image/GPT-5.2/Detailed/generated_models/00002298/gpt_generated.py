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
        L = 0.75
        W = 0.28043
        H = 0.02045
    
        cut_L = 0.318403
        cut_W = 0.157741
        cut_y_offset = 0.021963  # offset above midpoint of width (+Y)
    
        # --- Base solid ---
        part = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Cut-out (through cut) ---
        part = (
            part
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .center(0, cut_y_offset)          # centered along length (X=0), offset in width (Y)
            .rect(cut_L, cut_W)
            .cutThruAll()
        )
    
        # --- Rotate -90° about X axis around the global origin ---
        part = part.rotate((0, 0, 0), (1, 0, 0), -90)
    
        # --- Re-center the result so its bounding box center is at the origin ---
        solid = part.val()
        bb = solid.BoundingBox()
        cx = (bb.xmin + bb.xmax) / 2.0
        cy = (bb.ymin + bb.ymax) / 2.0
        cz = (bb.zmin + bb.zmax) / 2.0
        part = part.translate((-cx, -cy, -cz))
    
        return part
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00002298/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00002298/gpt_generated.step')
