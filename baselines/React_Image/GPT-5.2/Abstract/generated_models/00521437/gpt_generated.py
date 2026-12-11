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
        base_len = 120.0   # width/length (X)
        base_wid = 10.0    # height/width (Y) -> ~12x aspect ratio
        base_thk = 3.0     # slight extrusion (Z)
    
        # Holes: slightly less than half the base size in each direction
        hole_len = 50.0    # < base_len/2 = 60
        hole_wid = 4.0     # < base_wid/2 = 5
        margin_x = 10.0    # keep away from outer X edges
        margin_y = 2.0     # keep away from outer Y edges
    
        # Compute center positions for symmetric holes along X
        # Ensure: holes don't touch each other, and keep margin to edges.
        cx = (base_len / 2) - margin_x - (hole_len / 2)
        cy = 0.0
    
        # --- Model ---
        base = cq.Workplane("XY").rect(base_len, base_wid).extrude(base_thk)
    
        result = (
            base
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(-cx, cy), (cx, cy)])
            .rect(hole_len, hole_wid)
            .cutBlind(-base_thk)  # cut down through full thickness
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00521437/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00521437/gpt_generated.step')
