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
        # --- Parameters (units as given) ---
        height = 0.75
        od = 0.078575
        id_ = 0.058318
    
        cut_d = 0.078654  # diameter of semi-circular cut
        cut_r = cut_d / 2.0
    
        # --- Main tube (axis along Z) ---
        # Extrude upward then translate so the tube is centered about Z=0
        tube = (
            cq.Workplane("XY")
            .circle(od / 2.0)
            .circle(id_ / 2.0)
            .extrude(height)
            .translate((0, 0, -height / 2.0))
        )
    
        # --- Semi-cylindrical cutter ---
        # Make a full cylinder whose axis is along X, then keep only half with an intersection box.
        cutter_len = height * 1.6
    
        full_cyl = (
            cq.Workplane("YZ")      # normal is +X, so extrude goes along +X
            .circle(cut_r)
            .extrude(cutter_len)
            .translate((-cutter_len / 2.0, 0, 0))  # center along X
        )
    
        # Box used to keep only half of the cylinder: y >= 0 (in global coords here)
        half_box = (
            cq.Workplane("XY")
            .box(cutter_len * 2.0, cut_r * 2.0, cut_r * 2.0, centered=True)
            .translate((0, cut_r / 2.0, 0))  # shift so it covers y in [0, +cut_r]
        )
    
        semi_cyl = full_cyl.intersect(half_box)
    
        # Rotate about X to choose which half is removed; keep centered at tube mid (0,0,0)
        semi_cyl = semi_cyl.rotate((0, 0, 0), (1, 0, 0), 180)
    
        # --- Cut the semi-circular shape from the tube ---
        result = tube.cut(semi_cyl)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00520402/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00520402/gpt_generated.step')
