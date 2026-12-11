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
        # Main rectangle
        main_rect = cq.Workplane("XY").box(1.05, 0.375, 0.9)
    
        # Left groove (on -X side)
        left_groove = (
            main_rect.faces("<X").workplane(centerOption="CenterOfMass")
            .transformed(offset=(0, 0, 0))
            .rect(0.6, 0.15)  # Corrected dimensions (0.6 length, 0.15 width)
            .extrude(-0.9, combine=False)
        )
    
        # Right groove (on +X side)
        right_groove = (
            main_rect.faces(">X").workplane(centerOption="CenterOfMass")
            .transformed(offset=(0, 0, 0))
            .rect(0.6, 0.15)  # Corrected dimensions (0.6 length, 0.15 width)
            .extrude(-0.9, combine=False)
        )
    
        # Combine all parts
        final_result = main_rect.union(left_groove).union(right_groove)
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00520130/gpt_generated.stl')
