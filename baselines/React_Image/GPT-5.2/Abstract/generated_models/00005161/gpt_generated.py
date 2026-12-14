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
        # Parameters (mm)
        r1 = 30.0   # big cylinder radius
        h1 = 20.0   # big cylinder height
    
        r2 = 25.0   # smaller cylinder radius
        h2 = 35.0   # taller cylinder height (relative to h1)
    
        # Big cylinder: base at Z=0, extends upward
        big = cq.Workplane("XY").circle(r1).extrude(h1)
    
        # Second cylinder: starts at the base center (same plane as big's base) and extends upward
        # We sketch on the bottom face but extrude in +Z direction by h2.
        combined = (
            big
            .faces("<Z").workplane(centerOption="CenterOfMass")
            .circle(r2)
            .extrude(h2, combine=True)
        )
    
        return combined
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00005161/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00005161/gpt_generated.step')
