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
        big_len_x = 80.0   # big plate size in X
        big_wid_y = 50.0   # big plate size in Y
        big_thk_z = 6.0    # big plate extrusion (+Z)
    
        # smaller rectangle (approximately half length and width of the big)
        small_len_y = big_wid_y * 0.5   # along Y (on YZ plane)
        small_wid_z = big_len_x * 0.5   # along Z (on YZ plane)
    
        # smaller plate extrusion (in X), almost twice big thickness
        small_thk_x = big_thk_z * 1.9
    
        # --- Large rectangle in XY plane, extruded in +Z ---
        big_plate = (
            cq.Workplane("XY")
            .rect(big_len_x, big_wid_y, centered=True)
            .extrude(big_thk_z, combine=False)
        )
    
        # --- Smaller rectangle in YZ plane, extruded in +X ---
        # Place it so it connects at the +X edge of the big plate:
        # - YZ plane located at X = +big_len_x/2 (edge of big plate)
        # - keep centered in Y; center in Z at mid-thickness of big plate for a clean attachment
        hinge_plane = cq.Plane(origin=(big_len_x / 2.0, 0.0, big_thk_z / 2.0), xDir=(0, 1, 0), normal=(1, 0, 0))
    
        small_plate = (
            cq.Workplane(hinge_plane)
            .rect(small_len_y, small_wid_z, centered=True)
            .extrude(small_thk_x, combine=False)  # extrudes along +X (plane normal)
        )
    
        return big_plate.union(small_plate)
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00524912/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00524912/gpt_generated.step')
