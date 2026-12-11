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
        outer_radius = 0.75 / 2      # 0.375
        inner_radius = 0.3125 / 2    # 0.15625
        height = 1.5
    
        # Create the hollow cylinder oriented horizontally (axis along Y axis)
        # Use the XZ plane so the cylinder extends along Y
        result = (
            cq.Workplane("XZ")
            .circle(outer_radius)
            .extrude(height)
            .faces(">Y")
            .workplane()
            .circle(inner_radius)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00004596/gpt_generated.stl')
