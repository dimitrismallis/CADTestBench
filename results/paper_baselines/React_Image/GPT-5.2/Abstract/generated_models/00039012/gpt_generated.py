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
        pipe_len = 60.0
    
        # Use "inner circle positive extrusion" as the starting solid
        inner_r = 10.0
    
        # "outer circle negative extrusion" used as the cutting tool
        # Outer radius must be larger than inner radius to create a tube wall
        outer_r = 14.0
    
        # Thin flange at one end (very thin axially)
        flange_thk = 1.2
        flange_r = 20.0  # larger than pipe OD to form a flange ring
    
        # --- Model ---
        # 1) Positive extrusion for inner circle (a solid cylinder)
        core = cq.Workplane("XY").circle(inner_r).extrude(pipe_len)
    
        # 2) Negative extrusion for outer circle (subtract a larger cylinder)
        # Make the cut tool slightly longer to guarantee a clean cut through the core
        cut_tool = cq.Workplane("XY", origin=(0, 0, -1)).circle(outer_r).extrude(pipe_len + 2)
    
        pipe = core.cut(cut_tool)  # leaves a hollow annulus (tube)
    
        # 3) Add a very thin flange at one end (on +Z end)
        flange = (
            cq.Workplane("XY", origin=(0, 0, pipe_len))
            .circle(flange_r)
            .circle(outer_r)      # inner boundary of flange matches pipe OD
            .extrude(flange_thk)
        )
    
        final_result = pipe.union(flange)
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00039012/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00039012/gpt_generated.step')
