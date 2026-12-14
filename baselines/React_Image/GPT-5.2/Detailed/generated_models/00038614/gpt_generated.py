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
        # Parameters (units as given in prompt)
        outer_len = 1.5
        outer_wid = 1.5
        pad = 0.17649
        height = 0.00265
    
        inner_len = outer_len - 2 * pad
        inner_wid = outer_wid - 2 * pad
        if inner_len <= 0 or inner_wid <= 0:
            raise ValueError("Padding too large: inner dimensions become non-positive.")
    
        frame = (
            cq.Workplane("XY")
            .rect(outer_len, outer_wid)
            .rect(inner_len, inner_wid)      # second rect becomes an inner wire (hole) automatically
            .extrude(height)
        )
    
        return frame
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00038614/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00038614/gpt_generated.step')
