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
        # --- Units: meters -> millimeters (CadQuery default is mm) ---
        m = 1000.0
    
        # --- Given dimensions (meters) ---
        stem_len_m = 0.036      # vertical rectangle length in sketch (Y)
        stem_w_m   = 0.0135     # rectangle width in sketch (X)
        stem_h_m   = 0.9        # stem extrusion height (Z)
    
        bar_len_m  = 0.24       # horizontal rectangle length in sketch (X)
        bar_w_m    = 0.0135     # same width (Y)
        bar_extr_m = 0.036      # bar extrusion height (Z)
    
        attach_below_top_m = 0.15  # bar center position is 0.15 m below top of stem
    
        # --- Convert to mm ---
        stem_len = stem_len_m * m
        stem_w   = stem_w_m * m
        stem_h   = stem_h_m * m
    
        bar_len  = bar_len_m * m
        bar_w    = bar_w_m * m
        bar_extr = bar_extr_m * m
    
        attach_below_top = attach_below_top_m * m
    
        # --- Stem: bottom at Z=0, extrude upward ---
        stem = (
            cq.Workplane("XY")
            .rect(stem_w, stem_len)   # X by Y
            .extrude(stem_h)          # +Z from Z=0 to Z=stem_h
        )
    
        # --- Bar: extrude upward from a plane such that its center is 0.15 m below top ---
        bar_center_z = stem_h - attach_below_top
        bar_plane_z = bar_center_z - bar_extr / 2.0  # because extrude goes +Z
    
        bar = (
            cq.Workplane("XY", origin=(0, 0, bar_plane_z))
            .rect(bar_len, bar_w)     # X by Y, centered at origin
            .extrude(bar_extr)        # +Z
        )
    
        result = stem.union(bar)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00998300/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00998300/gpt_generated.step')
