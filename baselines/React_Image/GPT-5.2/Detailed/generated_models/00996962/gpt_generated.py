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
        # --- Parameters (units assumed mm unless your environment defines otherwise) ---
        L = 1.5
        W = 1.37143
        H = 0.078171
    
        slot_len_x = 0.085714          # slot length along X on the front face
        slot_height_z = H              # spans full plate height
        left_edge_offset = 0.685714    # distance from left edge of plate to left edge of slot
    
        # --- Derived placement ---
        # Plate is centered about origin in X, so left edge x = -L/2
        # Slot left edge x = -L/2 + left_edge_offset
        # Slot center x = slot_left_x + slot_len_x/2
        slot_left_x = -L / 2 + left_edge_offset
        slot_center_x = slot_left_x + slot_len_x / 2
    
        # Center slot vertically on the front face: z center at H/2 (since bottom at z=0 after extrude)
        slot_center_z = H / 2
    
        # --- Model ---
        plate = cq.Workplane("XY").rect(L, W).extrude(H)
    
        result = (
            plate
            .faces("<Y").workplane(centerOption="CenterOfMass")
            .center(slot_center_x, slot_center_z)  # workplane X->global X, Y->global Z on the front face
            .rect(slot_len_x, slot_height_z)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00996962/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00996962/gpt_generated.step')
