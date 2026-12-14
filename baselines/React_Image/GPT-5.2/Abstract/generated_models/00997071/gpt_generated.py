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
        main_len = 80.0   # X direction (long edge length)
        main_w   = 30.0   # Y direction
        tab_len  = 20.0   # how far tabs extend outward from the sides (±Y)
        tab_w    = 16.0   # tab width along X
        thick    = 10.0
    
        hole_d   = 26.0   # large hole diameter
    
        # Tabs attach centered on the longer edges (edges at Y = ±main_w/2)
        tab_y_off = main_w / 2 + tab_len / 2
    
        # --- 2D profile: main rectangle + two side tabs (as rectangles) ---
        # Build as multiple wires then combine them into a single face.
        profile = (
            cq.Workplane("XY")
            .rect(main_len, main_w)
            .center(0, tab_y_off).rect(tab_w, tab_len)
            .center(0, -2 * tab_y_off).rect(tab_w, tab_len)  # move from +tab_y_off down to -tab_y_off
            .combine()
        )
    
        # --- Extrude and cut center hole ---
        result = (
            profile
            .extrude(thick)
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .hole(hole_d)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00997071/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00997071/gpt_generated.step')
