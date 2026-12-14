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
        # Main square plate
        plate = cq.Workplane("XY").box(1.5, 1.5, 0.0255, centered=True)
        # Cutout rectangle in the center
        result = (
            plate
            .faces(">Z")
            .workplane()
            .rect(0.12, 0.24)
            .cutBlind(-0.0255)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00037161/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00037161/gpt_generated.step')
