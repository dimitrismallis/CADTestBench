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
        # Create a rounded rectangle by:
        # 1. Drawing a rectangle
        # 2. Extruding it to create a 3D solid
        # 3. Selecting the vertical edges
        # 4. Applying fillets to round the edges
        result = (
            cq.Workplane("XY")
            .rect(30, 20)  # 30mm wide, 20mm tall rectangle
            .extrude(10)   # Extrude 10mm in Z direction
            .edges("|Z")   # Select all vertical edges
            .fillet(5)     # Apply 5mm radius fillets to round the edges
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00004154/gpt_generated.stl')
