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
        # Create the base square plate: 1.5 x 1.5 x 0.0255
        base = cq.Workplane("XY").box(1.5, 1.5, 0.0255)
    
        # Cut a rectangular hole in the center: 0.12 x 0.24, through the full height
        result = (
            base
            .faces(">Z")
            .workplane()
            .rect(0.12, 0.24)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00037161/gpt_generated.stl')
