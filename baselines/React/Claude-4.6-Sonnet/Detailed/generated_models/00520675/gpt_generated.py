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
        # Create cylinder: height=0.6, diameter=1.5 (radius=0.75)
        # By default, cylinder is centered at origin: base at z=-0.3, top at z=0.3
        result = (
            cq.Workplane("XY")
            .cylinder(0.6, 0.75)
        )
    
        # Shell the top face inward by 0.075 units
        # Select the top face (>Z) and shell inward (negative = inward)
        result = result.faces(">Z").shell(-0.075)
    
        # Translate so the base is centered at the origin
        # Currently the cylinder is centered at z=0, so base is at z=-0.3
        # Translate by +0.3 in Z to bring base to z=0
        result = result.translate((0, 0, 0.3))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00520675/gpt_generated.stl')
