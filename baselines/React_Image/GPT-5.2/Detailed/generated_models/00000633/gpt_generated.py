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
        # Dimensions (units as provided)
        length = 0.75
        width = 0.1875
        height = 0.00391
        hole_d = 0.12512
    
        result = (
            cq.Workplane("XY")
            .box(length, width, height, centered=True)
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .hole(hole_d)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00000633/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00000633/gpt_generated.step')
