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
        # Create hexagon base
        hexagon = (
            cq.Workplane("XY")
            .polygon(6, 50)  # 6 sides, 50mm diameter
            .extrude(20)     # 20mm height
        )
    
        # Add rotated square on top
        result = (
            hexagon.faces(">Z")  # Select top face
            .workplane()         # Create workplane on top
            .rect(30, 30)        # 30x30mm square (smaller than hexagon)
            .rotate((0, 0, 0), (0, 0, 1), 45)  # Rotate 45 degrees around Z-axis
            .extrude(25)         # Extrude square 25mm upwards
            .edges("|Z").fillet(2)  # Add 2mm fillet to vertical edges
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00997785/gpt_generated.stl')
