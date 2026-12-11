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
        # Define dimensions
        length = 0.058594
        width = 0.75
        height = 0.216797
    
        # Calculate fillet radius
        fillet_radius = height - 0.1875
    
        # Create the base rectangle and extrude to create 3D solid
        result = cq.Workplane("XY").rect(length, width).extrude(height)
    
        # Apply fillets to vertical edges on one of the faces
        # Let's try filleting the vertical edges on one of the smaller faces (length faces)
        result = result.faces(">X").edges("|Z").fillet(fillet_radius)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00997681/gpt_generated.stl')
