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
        rect_length = 60.0  # X direction
        rect_width  = 30.0  # Y direction
        extrude_h   = 12.0  # Z direction
    
        # Model: rectangle sketch extruded into a solid
        result = (
            cq.Workplane("XY")
            .rect(rect_length, rect_width)
            .extrude(extrude_h)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00006863/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00006863/gpt_generated.step')
