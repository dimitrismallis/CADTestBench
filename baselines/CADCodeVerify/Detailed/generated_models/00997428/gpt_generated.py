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
        # Parameters
        outer_d = 0.503822
        inner_d = 0.426316
        height = 0.75
        hollow_depth = 0.710526
        rod_d = 0.05921
        rod_len = 0.631579
        rod_top_margin = 0.049342
    
        # Outer cylinder (bucket)
        bucket = (
            cq.Workplane("XY")
            .circle(outer_d / 2)
            .extrude(height)
        )
    
        # Hollow (inner cylinder, not through)
        bucket = (
            bucket
            .faces(">Z")
            .workplane()
            .circle(inner_d / 2)
            .cutBlind(-hollow_depth)
        )
    
        # Rod: horizontal cylinder, passes through bucket near top
        rod_z = height - rod_top_margin  # margin from top edge
        rod = (
            cq.Workplane("YZ")
            .workplane(offset=rod_z)
            .center(0, 0)
            .circle(rod_d / 2)
            .extrude(rod_len, both=True)
        )
    
        # Combine bucket and rod
        result = bucket.union(rod)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00997428/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00997428/gpt_generated.step')
