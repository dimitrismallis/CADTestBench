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
        # Create base rectangle with fillet and extrude
        result = (
            cq.Workplane("XY")
            .rect(50, 30)  # 50mm wide, 30mm tall rectangle
            .extrude(10)   # Extrude 10mm tall
            .edges("|Z")   # Select vertical edges
            .fillet(2)     # Add 2mm fillet to all vertical edges
        )
    
        # Add hole inset from top right corner
        result = (
            result
            .faces(">Z")  # Select top face
            .workplane()  # Create workplane on top face
            .move(15, 5)  # Move 5mm inset from right and top edges
            .hole(5)      # Create 5mm diameter hole
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00672352/gpt_generated.stl')
