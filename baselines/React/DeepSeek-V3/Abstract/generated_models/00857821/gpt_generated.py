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
        # Create 2D heart profile
        heart_profile = (
            cq.Workplane("XY")
            .moveTo(0, 15)
            .threePointArc((-5, 10), (-10, 0))
            .lineTo(0, -10)
            .lineTo(10, 0)
            .threePointArc((5, 10), (0, 15))
            .close()
        )
    
        # Extrude to create 3D solid
        heart = heart_profile.extrude(8)
    
        # Add fillets to all vertical edges
        heart = (
            heart
            .edges("|Z")  # Select all vertical edges
            .fillet(1.5)
        )
    
        return heart
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00857821/gpt_generated.stl')
