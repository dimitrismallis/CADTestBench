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
        # Parameters (units as provided)
        L = 1.49973      # overall length
        W = 0.16071      # overall width
        T = 0.05357      # thickness
        hole_d = 0.080357
    
        r = W / 2.0
        straight_len = L - 2.0 * r
        if straight_len <= 0:
            raise ValueError("Width too large compared to length; capsule straight section would be non-positive.")
    
        # Capsule outline (rectangle + semicircular ends)
        base = (
            cq.Workplane("XY")
            .slot2D(straight_len, W)   # length refers to straight portion
            .extrude(T)
        )
    
        # Place holes near the center of each semicircular end, but slightly inward
        # to ensure the hole is fully contained within the rounded end.
        inward = 0.25 * r
        x_end_center = straight_len / 2.0
        hole_pts = [(x_end_center - inward, 0.0), (-(x_end_center - inward), 0.0)]
    
        result = (
            base
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(hole_pts)
            .hole(hole_d)  # through-hole
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00032961/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00032961/gpt_generated.step')
