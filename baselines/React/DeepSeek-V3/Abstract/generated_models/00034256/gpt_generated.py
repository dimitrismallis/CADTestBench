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
        # Create U-shaped clamping bracket with improved geometry
        bracket = (
            cq.Workplane("XY")
            # Create U-shape in one sketch
            .moveTo(-15, 0)
            .lineTo(-15, 20)
            .lineTo(15, 20)
            .lineTo(15, 0)
            .lineTo(10, 0)
            .lineTo(10, 15)
            .lineTo(-10, 15)
            .lineTo(-10, 0)
            .close()
            .extrude(5)
            # Add fillets to inside corners
            .edges("|Z and <Y").fillet(2)
            # Close the open part with wider rectangle
            .faces(">Z")
            .workplane()
            .rect(40, 10)
            .extrude(5)
            # Add fillets to outer edges
            .edges("|Z and >Y").fillet(1)
        )
        return bracket
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00034256/gpt_generated.stl')
