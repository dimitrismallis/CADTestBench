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
        outer_size = 100  # mm
        inner_size = 90   # mm
        corner_radius = 10  # mm
        height = 30       # mm
    
        # Create outer square with rounded corners
        mold = (
            cq.Workplane("XY")
            .sketch()
            .rect(outer_size, outer_size)
            .vertices()
            .fillet(corner_radius)
            .finalize()
            .extrude(height)
        )
    
        # Create inner cutout
        mold = (
            mold.faces(">Z").workplane()
            .sketch()
            .rect(inner_size, inner_size)
            .vertices()
            .fillet(corner_radius * 0.8)  # Slightly smaller radius
            .finalize()
            .cutBlind(-height)  # Cut through same depth as extrusion
        )
    
        return mold
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, '/home/make/GIT_CODE/cad-experiments-runner/experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00997753/gpt_generated.stl')
