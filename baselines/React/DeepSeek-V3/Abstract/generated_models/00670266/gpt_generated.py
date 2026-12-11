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
        # Create base tag shape
        tag = (
            cq.Workplane("XY")
            .rect(30, 20)  # 30mm wide, 20mm tall
            .extrude(2)  # 2mm thickness
            .edges("|Z")  # Select vertical edges
            .fillet(5)  # Apply 5mm fillet to round the corners
        )
    
        # Add centered circular cutout slightly below top
        tag = (
            tag.faces(">Z")  # Select top face
            .workplane(offset=-1)  # Offset 1mm down from top surface
            .center(0, 3)  # Move 3mm down from center for better balance
            .hole(3)  # 3mm diameter hole
        )
    
        return tag
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00670266/gpt_generated.stl')
