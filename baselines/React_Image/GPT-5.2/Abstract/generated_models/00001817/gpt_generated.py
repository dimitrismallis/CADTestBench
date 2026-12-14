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
        top_len = 120.0
        top_wid = 80.0
        top_thk = 8.0
    
        leg_size = 10.0      # square cross-section
        leg_height = 70.0    # long legs
    
        # Keep legs slightly inset from the tabletop outer edges
        inset = 5.0
    
        # Corner locations for leg centers (under tabletop)
        x = top_len / 2 - inset - leg_size / 2
        y = top_wid / 2 - inset - leg_size / 2
        leg_pts = [( x,  y), (-x,  y), ( x, -y), (-x, -y)]
    
        # --- Model ---
        top = cq.Workplane("XY").box(top_len, top_wid, top_thk, centered=True)
    
        table = (
            top
            .faces("<Z").workplane(centerOption="CenterOfMass")
            .pushPoints(leg_pts)
            .rect(leg_size, leg_size)
            .extrude(-leg_height)  # extrude downward from bottom face
        )
    
        return table
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00001817/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00001817/gpt_generated.step')
