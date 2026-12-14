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
        w = 50.0          # width (X)
        h = 30.0          # height (Y)
        t = 3.0           # thickness (Z)
        corner_r = 6.0    # radius for top corner rounding
    
        hole_d = 6.0
        hole_drop = 6.0   # distance down from top edge to hole center
    
        # Base: extruded rectangle
        tag = cq.Workplane("XY").rect(w, h).extrude(t)
    
        # Round only the two "top" corners (the two vertical edges at +Y)
        # These are the vertical (|Z) edges whose center is at maximum Y.
        tag = tag.edges("|Z and >Y").fillet(corner_r)
    
        # Hole: on top face, centered in X, slightly below the top edge in Y
        tag = (
            tag.faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .center(0, (h / 2.0) - hole_drop)
            .hole(hole_d)
        )
    
        return tag
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00670266/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00670266/gpt_generated.step')
