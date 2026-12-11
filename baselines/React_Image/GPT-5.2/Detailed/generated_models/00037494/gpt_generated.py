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
        outer_size = 0.23077
        inside_padding = 0.023077
        inner_size = outer_size - 2 * inside_padding  # 0.184616 ~ 0.18462
        length_y = 0.75
    
        # XZ plane normal is +Y, so extrude() will go along +Y
        result = (
            cq.Workplane("XZ")
            .rect(outer_size, outer_size)
            .extrude(length_y)
            # Cut inner square: start from the +Y face and cut back along -Y
            .faces(">Y").workplane(centerOption="CenterOfMass")
            .rect(inner_size, inner_size)
            .cutBlind(-length_y)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00037494/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00037494/gpt_generated.step')
