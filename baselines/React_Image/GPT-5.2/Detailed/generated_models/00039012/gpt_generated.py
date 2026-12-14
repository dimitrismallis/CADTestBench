import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    INCH = 25.4
    
    def create_cad() -> cq.Workplane:
        # --- Given dimensions (inches) ---
        inner_d_in = 0.70248       # pipe ID
        flange_od_in = 0.825       # flange OD
        pipe_h_in  = 0.75          # pipe height
        flange_h_in = 0.01125      # flange thickness
    
        # Pipe OD is not specified in the prompt; to make a visible flange,
        # assume the pipe OD is slightly smaller than the flange OD.
        # (Keeps the flange as a lip at the base.)
        pipe_od_in = flange_od_in - 0.05  # 0.05" smaller than flange OD (assumption)
    
        # --- Convert to mm ---
        inner_d = inner_d_in * INCH
        flange_od = flange_od_in * INCH
        pipe_od = pipe_od_in * INCH
        pipe_h  = pipe_h_in * INCH
        flange_h = flange_h_in * INCH
    
        inner_r = inner_d / 2.0
        flange_r = flange_od / 2.0
        pipe_r = pipe_od / 2.0
    
        # 1) Pipe wall: annulus extruded to full height
        pipe = (
            cq.Workplane("XY")
            .circle(pipe_r)
            .circle(inner_r)
            .extrude(pipe_h)
        )
    
        # 2) Flange at the base: outer disk extruded thin, then hollowed to inner diameter
        flange = (
            cq.Workplane("XY")
            .circle(flange_r)
            .extrude(flange_h)
            .faces(">Z").workplane()
            .hole(inner_d, depth=flange_h)
        )
    
        result = pipe.union(flange)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00039012/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00039012/gpt_generated.step')
