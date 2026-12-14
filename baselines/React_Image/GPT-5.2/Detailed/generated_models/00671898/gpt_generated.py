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
        # --- Given parameters (units as provided) ---
        total_base_len = 0.676776
    
        seg_peak1   = 0.102138
        seg_trough1 = 0.059507
        seg_peak2   = 0.135891
        seg_trough2 = 0.05773
        seg_peak3   = 0.089704
    
        base_width = 0.20312     # used as the maximum height for side peaks (since only peaks/troughs given)
        extrude_len = 0.75
        x_translate = -0.349931
    
        # Cumulative x positions along the base
        s0 = 0.0
        s1 = s0 + seg_peak1
        s2 = s1 + seg_trough1
        s3 = s2 + seg_peak2
        s4 = s3 + seg_trough2
        s5 = s4 + seg_peak3
        s6 = total_base_len
    
        # Center triangle is equilateral over [s2, s4]
        base2 = (s4 - s2)
        h2 = base2 * math.sqrt(3) / 2.0
    
        # Choose acute scalene side peak heights, constrained by provided base_width
        # (prompt does not specify side heights; keep them below base_width for consistency)
        base1 = (s2 - s0)
        base3 = (s6 - s4)
        h1 = min(base_width, 0.85 * base1)
        h3 = min(base_width, 0.75 * base3)
    
        # Peak x positions as midpoints of their triangle spans
        x1 = (s0 + s2) / 2.0
        x2 = (s2 + s4) / 2.0
        x3 = (s4 + s6) / 2.0
    
        # Mountain silhouette (single connected profile) in XY: X=base, Y=height
        # Base is connected (y=0) with peaks at x1,x2,x3
        pts = [
            (s0, 0.0),
            (x1, h1),
            (s2, 0.0),
            (x2, h2),
            (s4, 0.0),
            (x3, h3),
            (s6, 0.0),
            (s0, 0.0),
        ]
    
        result = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(extrude_len)
            .translate((x_translate, 0, 0))
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00671898/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00671898/gpt_generated.step')
