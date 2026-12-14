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
        length = 0.75
        width = 0.75
        height = 0.1875
    
        # Remove the top-right quadrant to create an "L"
        cut_x = length / 2.0
        cut_y = width / 2.0
    
        # Base block
        result = cq.Workplane("XY").box(length, width, height, centered=(True, True, False))
    
        # Cut out the corner from the top, through the full height
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .center(length / 4.0, width / 4.0)   # move to top-right quadrant (since box is centered in XY)
            .rect(cut_x, cut_y)
            .cutBlind(-height)                   # cut down by full height
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00520150/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00520150/gpt_generated.step')
