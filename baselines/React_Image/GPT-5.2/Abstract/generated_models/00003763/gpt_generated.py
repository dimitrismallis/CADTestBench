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
        h1 = 30.0
        d1 = 30.0
    
        h2 = h1               # same height as first
        d2 = 18.0             # smaller diameter
    
        h3 = 15.0             # shorter height
        d3 = 40.0             # larger diameter than first two
    
        hole_d = 6.0          # small circular cut-out
    
        # --- Build stacked cylinders (coaxial) ---
        # Cylinder 1: base at Z=0, extends to +Z
        part = cq.Workplane("XY").cylinder(h1, d1 / 2.0, centered=(True, True, False))
    
        # Cylinder 2: connects to center of cylinder 1 top face
        part = (
            part.faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .cylinder(h2, d2 / 2.0, centered=(True, True, False))
        )
    
        # Cylinder 3: connects to center of cylinder 2 top face
        part = (
            part.faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .cylinder(h3, d3 / 2.0, centered=(True, True, False))
        )
    
        # --- Central cut-out through all three cylinders ---
        total_h = h1 + h2 + h3
        part = (
            part.faces("<Z")
            .workplane(centerOption="CenterOfMass")
            .hole(hole_d, depth=total_h + 1.0)  # +1 to guarantee full cut
        )
    
        return part
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00003763/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00003763/gpt_generated.step')
