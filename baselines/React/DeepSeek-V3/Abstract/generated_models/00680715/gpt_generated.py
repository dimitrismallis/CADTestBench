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
        # Create a thicker circular profile (3mm radius)
        profile = cq.Workplane("YZ").circle(3)
    
        # Create a larger circular path (20mm radius)
        path = cq.Workplane("XY").circle(20)
    
        # Sweep the profile along the path to create a proper torus
        ring = (
            cq.Workplane("XY")
            .circle(3)  # Cross-section circle
            .sweep(path.wire(), makeSolid=True)  # Explicitly use the wire for sweeping
        )
    
        return ring
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00680715/gpt_generated.stl')
