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
        height = 0.6
        diameter = 1.5
        radius = diameter / 2
        wall = 0.075
    
        cyl = (
            cq.Workplane("XY")
            .cylinder(height, radius)          # centered about Z=0 by default
            .faces(">Z")
            .shell(-wall)                      # inward shell, removes selected top face (open top)
            .translate((0, 0, height / 2))      # move so base is at Z=0, centered at origin in XY
        )
        return cyl
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00520675/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00520675/gpt_generated.step')
