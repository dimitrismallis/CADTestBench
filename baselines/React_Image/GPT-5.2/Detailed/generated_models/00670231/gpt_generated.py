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
        length = 0.9
        width = 1.5
        height = 0.75
    
        hole_d = 0.45
        hole_offset_left = 0.075  # from center toward left (-X)
    
        result = (
            cq.Workplane("XY")
            .box(length, width, height, centered=True)
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .center(-hole_offset_left, 0)
            .hole(hole_d)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00670231/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00670231/gpt_generated.step')
