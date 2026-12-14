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
        # Create base rectangle and extrude first
        result = (
            cq.Workplane("XY")
            .rect(50, 20)  # 50mm long, 20mm wide rectangle
            .extrude(5)  # Extrude to 5mm height
    
            # Round two corners on the top edge
            .edges("|Z and >Y")  # Select vertical edges on the top side
            .fillet(5)  # Round these edges with 5mm radius
    
            # Add holes near rounded corners
            .faces(">Z")  # Select top face
            .workplane()
            .center(-15, 0)  # Move workplane origin closer to one end
            .rarray(20, 1, 2, 1)  # Two holes spaced 20mm apart
            .hole(3)  # 3mm diameter holes
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00986712/gpt_generated.stl')
