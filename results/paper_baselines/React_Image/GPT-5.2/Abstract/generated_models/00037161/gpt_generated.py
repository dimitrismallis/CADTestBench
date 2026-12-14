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
        # Parameters (mm)
        square_size = 40.0      # side length of the square
        thickness   = 4.0       # extrusion thickness
        hole_w      = 8.0       # tiny rectangle width (X direction)
        hole_h      = 4.0       # tiny rectangle height (Y direction)
    
        # Base square plate
        result = (
            cq.Workplane("XY")
            .rect(square_size, square_size)
            .extrude(thickness)
            # Cut a small rectangular hole centered in the plate
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .rect(hole_w, hole_h)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00037161/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00037161/gpt_generated.step')
