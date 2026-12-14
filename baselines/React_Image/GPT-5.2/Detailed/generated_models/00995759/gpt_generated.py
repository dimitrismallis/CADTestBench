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
        # Parameters (units as given)
        L = 0.75      # length (X)
        W = 0.5       # width  (Y)
        H = 0.375     # height (Z)
    
        semi_d = 0.5357
        r = semi_d / 2.0
    
        # Base prism from a rectangle sketch
        base = cq.Workplane("XY").rect(L, W).extrude(H)
    
        # Cutout on a long side face (+X face).
        # Workplane on +X face => local 2D axes are Y (x-axis) and Z (y-axis).
        # Create a semicircle whose diameter lies on the face plane (flat edge on the face),
        # bulging into the solid when cut in the -X direction.
        result = (
            base
            .faces(">X").workplane(centerOption="CenterOfMass")
            # Define semicircle with diameter endpoints at (0, ±r) in (Y,Z) coordinates
            .moveTo(0, r)             # point A: (Y=0, Z=+r)
            .lineTo(0, -r)            # diameter line (flat edge) on the face
            .radiusArc((0, r), r)     # arc back to A with radius r (forms a semicircle)
            .close()
            .cutBlind(-L)             # cut into the solid (towards -X)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00995759/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00995759/gpt_generated.step')
