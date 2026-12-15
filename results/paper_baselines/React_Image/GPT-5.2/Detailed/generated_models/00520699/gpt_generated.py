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
        cyl_d = 0.15
        cyl_r = cyl_d / 2.0
        cyl_h = 0.0375
    
        stem_len = 0.691425
        stem_w   = 0.093715
        stem_h   = 0.02625  # slightly less than the cylinder height
    
        # Base cylinder (bulb)
        bulb = cq.Workplane("XY").circle(cyl_r).extrude(cyl_h)
    
        # Stem: position so its bottom sits on XY and its near edge touches the circle at +Y
        # Using a centered box placed with its center at:
        # y = cyl_r + stem_w/2 -> stem's near (-Y) edge at y=cyl_r (tangent to bulb)
        stem = (
            cq.Workplane("XY")
            .box(stem_len, stem_w, stem_h, centered=(True, True, False))
            .translate((0, cyl_r + stem_w / 2.0, 0))
        )
    
        # Union stem to bulb
        thermo = bulb.union(stem)
    
        # Rotate for "proper orientation": make long axis vertical (along Z)
        # Initially the stem is along X, so rotate about Y by +90 degrees to align X -> Z
        thermo = thermo.rotate((0, 0, 0), (0, 1, 0), 90)
    
        return thermo
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00520699/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00520699/gpt_generated.step')
