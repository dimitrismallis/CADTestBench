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
        cyl_d = 0.02262
        cyl_r = cyl_d / 2.0
        cyl_h = 0.75
    
        hole_d = 0.015476
        hole_r = hole_d / 2.0
    
        # Use the given three values as AXIAL distances from the respective ends:
        z_from_top = 0.004167
        z_from_bottom_1 = 0.123228
        z_from_bottom_2 = 0.06399
    
        z_top = cyl_h / 2.0 - z_from_top
        z_bot1 = -cyl_h / 2.0 + z_from_bottom_1
        z_bot2 = -cyl_h / 2.0 + z_from_bottom_2
    
        # Radial placement: near outer surface; make one bottom hole slightly closer to center
        inset_common = 0.003  # from OD inward
        inset_closer = 0.005  # slightly more inset => closer to center
    
        def clamp_inset(inset: float) -> float:
            max_inset = max(cyl_r - hole_r, 0.0)
            return min(max(inset, 0.0), max_inset)
    
        inset_common = clamp_inset(inset_common)
        inset_closer = clamp_inset(inset_closer)
    
        y_top = cyl_r - inset_common
        y_bot_outer = cyl_r - inset_common
        y_bot_inner = cyl_r - inset_closer
    
        base = cq.Workplane("XY").cylinder(cyl_h, cyl_r)
    
        cutter_len = cyl_d * 4.0
        holes = (
            cq.Workplane("YZ")
            .pushPoints([(y_top, z_top), (y_bot_outer, z_bot1), (y_bot_inner, z_bot2)])
            .circle(hole_r)
            .extrude(cutter_len, both=True, combine=False)
        )
    
        part = base.cut(holes)
    
        # Orientation: rotate axis to +X and translate slightly
        part = (
            part
            .rotate((0, 0, 0), (0, 1, 0), 90)
            .translate((0.0, 0.0, cyl_d * 0.5))
        )
    
        return part
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00521230/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00521230/gpt_generated.step')
