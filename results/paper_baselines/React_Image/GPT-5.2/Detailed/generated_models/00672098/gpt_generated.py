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
        # Base dimensions
        L = 0.337772   # X length
        W = 0.75       # Y width
        H = 0.021792   # Z height
    
        # Margins to leave
        margin_side = 0.01816  # left/right margins (X)
        margin_top  = 0.01816  # remaining thickness on the closed end of the U (Y- end)
    
        # Small extra extrusion of the U-profile
        u_extrude = 0.005
    
        # Cut rectangle dimensions: open at +Y by reaching the outer edge
        cut_L = L - 2 * margin_side
        cut_W = W - margin_top
    
        if cut_L <= 0 or cut_W <= 0:
            raise ValueError("Margins are too large for the given base dimensions.")
    
        # Position cut so its top edge hits +W/2 (opening the U at +Y)
        cut_center_y = (W / 2) - (cut_W / 2)
    
        # Base
        base = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # Subtract cut to create U-shaped plate
        u_plate = (
            base
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, cut_center_y)
            .rect(cut_L, cut_W)
            .cutThruAll()
        )
    
        # Extrude the same U-profile upward slightly (add material above)
        final_result = (
            u_plate
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(L, W)  # outer boundary
            .center(0, cut_center_y)
            .rect(cut_L, cut_W)  # inner void that reaches +Y edge
            .extrude(u_extrude, combine=True)
        )
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00672098/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00672098/gpt_generated.step')
