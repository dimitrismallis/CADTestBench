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
        outer_d = 40.0
        inner_d = 24.0
        length_x = 15.0
    
        ring = (
            cq.Workplane("YZ")               # normal is +X, so extrude goes along X
            .circle(outer_d / 2)
            .circle(inner_d / 2)             # second circle makes an annulus (pending wire with a hole)
            .extrude(length_x)               # extrude along +X
        )
    
        return ring
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00680715/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00680715/gpt_generated.step')
