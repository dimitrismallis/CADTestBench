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
        # Dimensions (units as given)
        L = 0.333015
        W = 0.908225
        H = 0.006055
    
        s = 0.090822  # square cutout size
    
        # Centers of corner cutouts (inset by half cutout size)
        cx = L / 2 - s / 2
        cy = W / 2 - s / 2
        corner_pts = [(-cx, -cy), (-cx, cy), (cx, -cy), (cx, cy)]
    
        plate = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # Cut corner squares all the way through the plate
        result = (
            plate
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(corner_pts)
            .rect(s, s)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00670274/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00670274/gpt_generated.step')
