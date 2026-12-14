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
        length = 140.0          # overall length of plate
        width = 30.0            # overall width; end radius = width/2
        thickness = 4.0
    
        end_r = width / 2.0
    
        hole_d = 6.0
        # 0 -> at semicircle centers; positive -> move slightly toward the middle
        hole_inset = 0.0
    
        # Centers of semicircular ends for a slot/capsule of overall length = length
        x_end = (length / 2.0) - end_r
    
        hole_pts = [
            (-x_end + hole_inset, 0.0),
            ( x_end - hole_inset, 0.0),
        ]
    
        # --- Build capsule plate ---
        plate = (
            cq.Workplane("XY")
            # slot2D(length, diameter) -> capsule profile with semicircular ends
            .slot2D(length=length, diameter=width, angle=0)
            .extrude(thickness)
        )
    
        # --- Holes ---
        result = (
            plate
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(hole_pts)
            .hole(hole_d)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00032961/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00032961/gpt_generated.step')
