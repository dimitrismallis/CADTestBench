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
        # Main block: 0.75 (X) x 0.5 (Y) x 0.75 (Z)
        main = cq.Workplane("XY").box(0.75, 0.5, 0.75, centered=True)
    
        # On the top face, create the cutout rectangle (0.25 x 0.5)
        # The rectangle should be centered along X, and span the full width (Y)
        # The top face is at Z = +0.75/2 = 0.375
        # The cutout should be aligned with the top edge (i.e., at Y=0), so we need to move the workplane to the top face
        # and position the rectangle at X=0, Y=0 (since the main block is centered)
        cutout = (
            main
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .center(0, 0)  # Centered along X and Y
            .rect(0.25, 0.5)
            .cutBlind(-0.25)  # Cut downward by 0.25 units
        )
        return cutout
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00682073/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00682073/gpt_generated.step')
