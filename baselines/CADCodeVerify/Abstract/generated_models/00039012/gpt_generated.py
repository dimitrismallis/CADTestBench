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
        pipe_outer_d = 20.0    # Outer diameter of pipe
        pipe_inner_d = 16.0    # Inner diameter of pipe
        pipe_length  = 60.0    # Length of pipe
        flange_thickness = 2.0 # Thickness of flange
        flange_od = 28.0       # Outer diameter of flange
    
        # --- Model ---
        # 1. Outer profile: pipe + flange
        outer = (
            cq.Workplane("XY")
            .circle(flange_od/2)
            .extrude(flange_thickness)  # Flange disk
            .faces(">Z").workplane()
            .circle(pipe_outer_d/2)
            .extrude(pipe_length)       # Pipe body
        )
    
        # 2. Inner cutout: through pipe and flange
        inner = (
            cq.Workplane("XY")
            .circle(pipe_inner_d/2)
            .extrude(pipe_length + flange_thickness)
        )
    
        # 3. Subtract inner from outer to make hollow pipe with flange
        result = outer.cut(inner)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00039012/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00039012/gpt_generated.step')
