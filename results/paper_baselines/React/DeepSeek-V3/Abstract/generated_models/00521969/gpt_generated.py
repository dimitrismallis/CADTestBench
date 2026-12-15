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
        # First create a box, then fillet its edges to make it rounded
        result = (
            cq.Workplane("XY")
            .rect(20, 20)  # Create a 20x20mm square profile
            .extrude(10)   # Extrude to create a 3D box
            .edges("|Z")   # Select all vertical edges
            .fillet(3)     # Apply 3mm fillet to each vertical edge
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00521969/gpt_generated.stl')
