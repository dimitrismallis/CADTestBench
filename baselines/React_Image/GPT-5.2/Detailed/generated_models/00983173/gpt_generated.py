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
        IN = 25.4  # mm per inch
    
        # --- Parameters (inches) ---
        plate_xy = 1.3125
        plate_h = 0.0625
    
        hole_d = 0.05
        corner_offset = 0.10  # "near a corner" (chosen reasonable offset)
    
        tube_od = 1.0
        tube_id = 0.9375
        tube_h = 0.6875
    
        z_shift = 0.03125
    
        # --- Convert to mm ---
        plate_xy_mm = plate_xy * IN
        plate_h_mm = plate_h * IN
    
        hole_d_mm = hole_d * IN
        corner_offset_mm = corner_offset * IN
    
        tube_od_mm = tube_od * IN
        tube_id_mm = tube_id * IN
        tube_h_mm = tube_h * IN
    
        z_shift_mm = z_shift * IN
    
        # --- Plate ---
        plate = cq.Workplane("XY").rect(plate_xy_mm, plate_xy_mm).extrude(plate_h_mm)
    
        # --- Corner holes (through plate) ---
        x = plate_xy_mm / 2 - corner_offset_mm
        y = plate_xy_mm / 2 - corner_offset_mm
        hole_pts = [(x, y), (-x, y), (-x, -y), (x, -y)]
    
        plate = (
            plate.faces(">Z")
            .workplane()
            .pushPoints(hole_pts)
            .hole(hole_d_mm)  # through-hole
        )
    
        # --- Hollow cylinder (tube) ---
        tube = (
            cq.Workplane("XY")
            .circle(tube_od_mm / 2)
            .circle(tube_id_mm / 2)
            .extrude(tube_h_mm)
            .translate((0, 0, -tube_h_mm / 2))  # center about Z=0
        )
    
        # --- Assembly and global Z shift ---
        result = plate.union(tube).translate((0, 0, z_shift_mm))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00983173/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00983173/gpt_generated.step')
