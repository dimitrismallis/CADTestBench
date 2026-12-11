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
        base_len = 0.95149
        height = 0.15482
        extrude_h = 0.11183
    
        # Isosceles triangle vertices (base on Y=0, centered on X=0)
        pts = [
            (-base_len / 2.0, 0.0),
            ( base_len / 2.0, 0.0),
            (0.0, height),
        ]
    
        result = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(extrude_h)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00520453/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00520453/gpt_generated.step')
