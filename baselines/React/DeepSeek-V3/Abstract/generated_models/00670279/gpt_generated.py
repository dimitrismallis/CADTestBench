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
        # Create ring in XZ plane (extrusion will be along Y-axis)
        ring = (
            cq.Workplane("XZ")  # Workplane for Y-axis extrusion
            .circle(10)         # Outer radius
            .circle(8)          # Inner radius (creates a ring)
            .extrude(20)        # Extrude along Y-axis (normal to XZ plane)
        )
        return ring
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00670279/gpt_generated.stl')
