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
        # Create a rectangular plate
        plate = (
            cq.Workplane("XY")
            .rect(50, 30)  # 50mm x 30mm rectangle
            .extrude(5)    # 5mm thickness
        )
    
        # Add two symmetric holes with increased offset
        result = (
            plate.faces(">Z")  # Select top face
            .workplane()       # Create workplane on top face
            .rect(40, 20, forConstruction=True)  # Larger construction rectangle for wider hole spacing
            .vertices()        # Select all vertices of construction rectangle
            .hole(3)           # 3mm diameter holes
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00033093/gpt_generated.stl')
