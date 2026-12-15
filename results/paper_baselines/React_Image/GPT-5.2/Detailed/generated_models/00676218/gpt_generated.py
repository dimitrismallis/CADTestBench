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
        # Parameters (units as given by prompt)
        base_size = 1.5
        h = 0.023438
        margin_each_side = 0.05625  # reduction on each side
    
        top_size = base_size - 2 * margin_each_side
        if top_size <= 0:
            raise ValueError("Top square size is non-positive; check margin/base_size parameters.")
    
        # Base square extruded
        result = cq.Workplane("XY").rect(base_size, base_size).extrude(h)
    
        # Smaller square on top, centered, extruded by same height
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(top_size, top_size)
            .extrude(h)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00676218/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00676218/gpt_generated.step')
