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
        # Create a rectangle with all edges filleted
        result = (
            cq.Workplane("XY")
            .rect(30, 20)  # 30mm x 20mm rectangle
            .extrude(10)   # Extrude to 10mm height
            .edges()       # Select all edges (both vertical and horizontal)
            .fillet(3)     # Apply 3mm fillet to all edges
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00681463/gpt_generated.stl')
