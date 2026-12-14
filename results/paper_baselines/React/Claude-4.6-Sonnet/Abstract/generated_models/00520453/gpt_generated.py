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
        # Define the isosceles triangle vertices
        # Base width: 20mm, Height: 80mm (making it "long")
        base_width = 20.0
        height = 80.0
    
        # Vertices:
        # Bottom-left: (-base_width/2, 0)
        # Bottom-right: (base_width/2, 0)
        # Apex: (0, height)
    
        half_base = base_width / 2.0
    
        result = (
            cq.Workplane("XY")
            .moveTo(-half_base, 0)
            .lineTo(half_base, 0)
            .lineTo(0, height)
            .close()
            .extrude(10)  # Extrude 10mm in Z direction
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00520453/gpt_generated.stl')
