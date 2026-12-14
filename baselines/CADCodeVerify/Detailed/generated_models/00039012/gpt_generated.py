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
        # --- Parameters (inches to mm) ---
        inner_d_in = 0.70248
        outer_d_in = 0.825
        pipe_height_in = 0.75
        flange_thickness_in = 0.01125
    
        inner_d = inner_d_in * 25.4
        outer_d = outer_d_in * 25.4
        pipe_height = pipe_height_in * 25.4
        flange_thickness = flange_thickness_in * 25.4
    
        # --- Pipe body (hollow cylinder) ---
        # The pipe is a tube: outer diameter = inner diameter (no wall specified), so assume a thin wall (use outer diameter for flange only)
        # But the prompt says "positive extrusion for the inner circle" (should be outer, but follow prompt: pipe is a tube with ID=0.70248")
        # We'll make a thin wall pipe by extruding a circle (ID) and then cutting a hole (ID), but since no wall is specified, let's make a 1mm wall for visualization.
        wall_thickness = 1.0  # mm
    
        # Main pipe (hollow cylinder)
        pipe = (
            cq.Workplane("XY")
            .circle((inner_d/2) + wall_thickness)
            .circle(inner_d/2)
            .extrude(pipe_height)
        )
    
        # --- Flange (thin annulus at base) ---
        flange = (
            cq.Workplane("XY")
            .circle(outer_d/2)
            .circle(inner_d/2)
            .extrude(flange_thickness)
        )
    
        # --- Combine: flange at base, pipe on top ---
        result = flange.add(pipe.translate((0, 0, flange_thickness)))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00039012/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00039012/gpt_generated.step')
