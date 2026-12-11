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
        L = 1.5
        W = 0.52105
        H = 0.15789
    
        semi_d = (L / 2.0) + 2.0 * 0.067116
        r = semi_d / 2.0
    
        base = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # Cut a semicircular profile from the +Y long face, through the entire width.
        # Long face plane is XZ; in the workplane: x->X (length), y->Z (height).
        # Build half-disk with diameter on Z=0 line and arc bulging upward (+Z in sketch),
        # then cut inward (normal to face) by the full width W to guarantee through-cut.
        result = (
            base
            .faces(">Y").workplane(centerOption="CenterOfMass")
            .moveTo(-r, 0)
            .lineTo(r, 0)
            .threePointArc((0, r), (-r, 0))
            .close()
            .cutBlind(W)  # cut through the entire width from this face
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00006892/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00006892/gpt_generated.step')
