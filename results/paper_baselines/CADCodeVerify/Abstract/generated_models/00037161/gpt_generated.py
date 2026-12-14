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
        square_size = 20
        thickness = 2
        hole_size = 2
    
        # Create the square plate
        result = (
            cq.Workplane("XY")
            .rect(square_size, square_size)
            .extrude(thickness)
        )
    
        # Cut a tiny rectangle in the center
        result = (
            result
            .faces(">Z")
            .workplane()
            .rect(hole_size, hole_size)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00037161/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00037161/gpt_generated.step')
