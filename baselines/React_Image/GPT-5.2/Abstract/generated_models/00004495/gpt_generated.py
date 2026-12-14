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
        height = 40.0
        outer_radius = 20.0
        wall_thickness = 3.0
        inner_radius = outer_radius - wall_thickness
    
        # Outer solid cylinder
        outer = cq.Workplane("XY").cylinder(height, outer_radius)
    
        # Inner cylinder to subtract (same height for a through hollow)
        inner = cq.Workplane("XY").cylinder(height + 0.2, inner_radius)  # slight overshoot for robustness
    
        # Hollow cylinder
        hollow = outer.cut(inner)
    
        return hollow
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00004495/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00004495/gpt_generated.step')
