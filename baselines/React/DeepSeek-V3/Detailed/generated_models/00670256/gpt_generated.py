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
        # Dimensions
        outer_length = 0.1875
        outer_width = 0.1875
        height = 0.75
        wall_thickness = 0.014063
    
        # Calculate inner dimensions
        inner_length = outer_length - 2 * wall_thickness
        inner_width = outer_width - 2 * wall_thickness
    
        # Create pipe by making outer box and cutting inner box
        pipe = (
            cq.Workplane("XY")
            .box(outer_length, outer_width, height)  # Outer box
            .faces(">Z").workplane()
            .box(inner_length, inner_width, height, combine="cut")  # Cut inner box
        )
    
        return pipe
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00670256/gpt_generated.stl')
