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
        # Define parameters for the L-bracket
        leg_length = 20.0     # Length of each leg of the L
        leg_width = 5.0       # Width/thickness of each leg
        extrude_depth = 5.0   # Depth of extrusion
        fillet_radius = 1.0   # Radius for edge fillets
    
        # Create the L shape by drawing the profile manually
        l_bracket = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(leg_length, 0)
            .lineTo(leg_length, leg_width)
            .lineTo(leg_width, leg_width)
            .lineTo(leg_width, leg_length)
            .lineTo(0, leg_length)
            .close()
            .extrude(extrude_depth)
            .edges("|Z")  # Select vertical edges for filleting
            .fillet(fillet_radius)
        )
    
        return l_bracket
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00996329/gpt_generated.stl')
