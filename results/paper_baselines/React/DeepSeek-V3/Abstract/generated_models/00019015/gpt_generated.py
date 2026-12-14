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
        # Create the short, wide cylinder
        cylinder = cq.Workplane("XY").cylinder(10, 50/2)
    
        # Create the narrow rectangular prism (box) and add fillets
        box = (
            cq.Workplane("XY")
            .box(60, 10, 5)
            .edges("|Z").fillet(1)  # Fillet vertical edges
            .edges("|X").fillet(1)  # Fillet horizontal edges
        )
    
        # Position the box on top of the cylinder
        # 10/2 (half cylinder height) + 5/2 (half box height) = 7.5mm total
        box = box.translate((0, 0, 7.5))
    
        # Combine both objects
        final_result = cylinder.add(box)
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00019015/gpt_generated.stl')
