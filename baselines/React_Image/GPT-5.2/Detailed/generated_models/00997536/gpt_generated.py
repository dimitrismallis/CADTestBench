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
        outer_d = 0.988192
        height = 0.75
    
        oct_d = 0.79436          # interpreted as polygon "diameter" (across vertices), per CadQuery polygon API
        oct_sides = 8
    
        # Outer cylinder: sketch circle then extrude
        part = (
            cq.Workplane("XY")
            .circle(outer_d / 2.0)
            .extrude(height)
        )
    
        # Octagonal through-hole: sketch on top face then cut through all
        part = (
            part
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .polygon(oct_sides, oct_d)
            .cutThruAll()
        )
    
        return part
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00997536/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00997536/gpt_generated.step')
