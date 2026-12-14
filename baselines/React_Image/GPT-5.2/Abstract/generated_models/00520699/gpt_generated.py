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
        bulb_r = 6.0
        bulb_h = 4.0          # circle extrude height
        stem_len = 90.0
        stem_w = 8.0
        stem_h = 3.2          # slightly less than bulb_h
    
        # Bulb: small circle extruded
        bulb = cq.Workplane("XY").circle(bulb_r).extrude(bulb_h)
    
        # Stem: very long rectangle whose bottom edge touches the bulb's top edge (y = +bulb_r)
        # Place rectangle centered in X, with its lower edge at y=bulb_r
        stem = (
            cq.Workplane("XY")
            .center(0, bulb_r + stem_w / 2.0)
            .rect(stem_w, stem_len)
            .extrude(stem_h)
        )
    
        # Union to form thermometer-like shape
        final_result = bulb.union(stem)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00520699/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00520699/gpt_generated.step')
