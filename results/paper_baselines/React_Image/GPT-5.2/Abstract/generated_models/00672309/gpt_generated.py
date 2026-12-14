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
        # --- Parameters ---
        R_outer = 20.0          # outer radius of cylinder
        H = 12.0                # cylinder height (short)
        R_hole = R_outer * 0.5  # inner hole radius ~ half of outer
    
        channel_sq = 6.0        # square size for the side channel
    
        # Place square so it clearly intersects the cylinder OD:
        # right edge beyond OD, left edge inside OD
        # For a centered square, right edge = cx + channel_sq/2.
        # Set right edge = R_outer + channel_sq/2 -> cx = R_outer
        channel_center_x = R_outer
    
        # --- Build base cylinder ---
        result = cq.Workplane("XY").circle(R_outer).extrude(H)
    
        # --- Cut central hole (through) ---
        result = result.faces(">Z").workplane().circle(R_hole).cutThruAll()
    
        # --- Cut side channel (square cut, through height) ---
        result = (
            result
            .faces(">Z").workplane()
            .center(channel_center_x, 0)
            .rect(channel_sq, channel_sq)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00672309/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00672309/gpt_generated.step')
