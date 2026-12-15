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
        stem_len = 120.0          # long vertical rectangle length (Y)
        width = 20.0              # same width for stem and bar (X)
        bar_len = stem_len / 4.0  # ~1/4 of stem length (Y)
        thickness = 6.0           # extrusion (Z)
    
        # Attach bar near the top of the stem
        y_bar_center = stem_len/2 - bar_len/2 - 8.0
    
        # Skew via shear: top shifted in +X relative to bottom
        x_skew_at_top = 10.0
        k = x_skew_at_top / thickness  # x' = x + k*z
    
        # --- Build stem solid ---
        stem = cq.Workplane("XY").rect(width, stem_len).extrude(thickness)
    
        # --- Build bar solid (same width, shorter length) and union to stem ---
        bar = (
            cq.Workplane("XY")
            .center(0, y_bar_center)
            .rect(width, bar_len)
            .extrude(thickness)
        )
    
        t_solid = stem.union(bar)
    
        # --- Apply shear transform to skew the solid ---
        shear_mtx = cq.Matrix([
            [1, 0, k, 0],
            [0, 1, 0, 0],
            [0, 0, 1, 0],
            [0, 0, 0, 1],
        ])
    
        skewed_shape = t_solid.val().transformGeometry(shear_mtx)
        return cq.Workplane("XY").newObject([skewed_shape])
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00998300/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00998300/gpt_generated.step')
