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
        # --- Parameters ---
        plate_L = 80.0   # overall length in X
        plate_W = 50.0   # overall width in Y
        plate_T = 4.0    # thickness in Z (slight extrude)
    
        # Inner rectangular hole ~1/4 of outer rectangle area (half in each dimension)
        hole_L = plate_L * 0.5
        hole_W = plate_W * 0.5
    
        # Small clearance from the bottom edge (in Y direction)
        bottom_gap = 4.0
    
        # Shift the hole downward (toward -Y), leaving a gap to the bottom edge:
        # Bottom edge of plate is at y = -plate_W/2
        # Bottom edge of hole should be at y = -plate_W/2 + bottom_gap
        hole_center_y = (-plate_W / 2.0 + bottom_gap) + (hole_W / 2.0)
    
        # --- Model ---
        plate = (
            cq.Workplane("XY")
            .rect(plate_L, plate_W)
            .extrude(plate_T)
        )
    
        result = (
            plate
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .center(0, hole_center_y)           # place hole near bottom edge with a small gap
            .rect(hole_L, hole_W)
            .extrude(-plate_T, combine="cut")   # negative extrude to create the rectangular hole
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00684686/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00684686/gpt_generated.step')
