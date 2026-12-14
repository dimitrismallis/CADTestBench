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
        outer_r = 20.0
        inner_r = 14.0
        height  = 40.0
    
        # sector to remove (in degrees)
        cut_angle = 80.0          # missing portion size
        cut_start = -cut_angle/2  # centered about +X direction
    
        # --- Build hollow cylinder (pipe) ---
        pipe = (
            cq.Workplane("XY")
            .circle(outer_r)
            .circle(inner_r)
            .extrude(height)
        )
    
        # --- Build a solid "sector cutter" that spans the full outer radius ---
        # Make a 2D sector wire (center -> arc -> center), then extrude through height
        a0 = math.radians(cut_start)
        a1 = math.radians(cut_start + cut_angle)
    
        p0 = (outer_r * math.cos(a0), outer_r * math.sin(a0))
        p1 = (outer_r * math.cos(a1), outer_r * math.sin(a1))
    
        sector_cutter = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(p0[0], p0[1])
            .radiusArc(p1, outer_r)  # arc on outer radius
            .close()
            .extrude(height)
        )
    
        # --- Cut the sector from the pipe ---
        result = pipe.cut(sector_cutter)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00995686/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00995686/gpt_generated.step')
