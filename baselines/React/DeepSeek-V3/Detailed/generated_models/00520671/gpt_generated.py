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
        # Create base cylinder
        base = cq.Workplane("XY").circle(1.5/2).extrude(0.06)
    
        # Add central cylinder
        model = base.faces(">Z").workplane().circle(0.75/2).extrude(0.375)
    
        # Create and position the rectangular cutout
        # Calculate position: padding (0.12) + half rectangle width (0.45/2) from edge
        cutout_x = (1.5/2) - 0.12 - (0.45/2)
        cutout = (
            cq.Workplane("XY")
            .transformed(offset=(cutout_x, 0, 0))  # Position to right side
            .rect(0.21, 0.45)  # Create rectangle
            .extrude(0.06)  # Only cut through base cylinder height
        )
    
        # Subtract cutout from model
        final_result = model.cut(cutout)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00520671/gpt_generated.stl')
