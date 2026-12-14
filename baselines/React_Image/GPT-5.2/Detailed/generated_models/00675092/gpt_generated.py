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
        base = 0.75      # along X in ZX plane
        height = 0.75    # along Z in ZX plane
        thickness = 0.03 # extrude along Y
    
        # Sketch right triangle in ZX plane (2D coords are X (horizontal), Z (vertical))
        tri = (
            cq.Workplane("ZX")
            .moveTo(0, 0)
            .lineTo(base, 0)
            .lineTo(0, height)
            .close()
        )
    
        prism = tri.extrude(thickness)
    
        # Center along Y axis (extrusion from y=0..thickness -> shift to -thickness/2..+thickness/2)
        prism = prism.translate((0, -thickness / 2.0, 0))
    
        return prism
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00675092/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00675092/gpt_generated.step')
