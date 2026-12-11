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
        # Main box: 0.75 x 0.75 x 0.25, centered at origin in XY, from Z=0 to Z=0.25
        main_box = (
            cq.Workplane("XY")
            .box(0.75, 0.75, 0.25, centered=(True, True, False))
        )
    
        # The main box spans:
        # X: -0.375 to 0.375
        # Y: -0.375 to 0.375
        # Z: 0 to 0.25
    
        # Top-right corner of main square is at (0.375, 0.375)
        # Smaller square (0.15 x 0.15) with top-right corner at (0.375, 0.375)
        # Center of smaller square: (0.375 - 0.075, 0.375 - 0.075) = (0.3, 0.3)
    
        # Negative extrude from the top face downward by 0.5 units
        result = (
            main_box
            .faces(">Z")
            .workplane()
            .center(0.3, 0.3)
            .rect(0.15, 0.15)
            .cutBlind(0.5)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00520976/gpt_generated.stl')
