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
        base_d = 1.5
        base_h = 0.114796
    
        top_d = 1.17857
        top_h = 0.306123
    
        # Base cylinder: circle extruded in +Z from the XY plane
        base = cq.Workplane("XY").circle(base_d / 2).extrude(base_h)
    
        # Top cylinder: create at XY plane, then translate to sit on top of base
        top = (
            cq.Workplane("XY")
            .circle(top_d / 2)
            .extrude(top_h)
            .translate((0, 0, base_h))
        )
    
        # Combine into a single object
        result = base.union(top)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00004935/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00004935/gpt_generated.step')
