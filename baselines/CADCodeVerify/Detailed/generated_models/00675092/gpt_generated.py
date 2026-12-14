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
        base = 0.75
        height = 0.75
        thickness = 0.03
    
        # Draw right triangle in ZX plane (workplane "XZ")
        # Vertices: (0,0), (base,0), (0,height)
        tri = (
            cq.Workplane("XZ")
            .moveTo(0, 0)
            .lineTo(base, 0)
            .lineTo(0, height)
            .close()
            .extrude(thickness)
            .translate((0, -thickness/2, 0))  # Center along Y
        )
        return tri
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00675092/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00675092/gpt_generated.step')
