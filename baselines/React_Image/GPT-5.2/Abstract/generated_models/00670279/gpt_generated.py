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
        outer_radius = 20.0
        inner_radius = 12.0
        length_y = 40.0  # extrusion distance along Y
    
        # Build ring profile on XZ plane, then extrude along +Y
        ring = (
            cq.Workplane("XZ")
            .circle(outer_radius)
            .circle(inner_radius)
            .extrude(length_y)  # normal of XZ plane is +Y
        )
    
        return ring
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00670279/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00670279/gpt_generated.step')
