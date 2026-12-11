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
        # Create a hexagon shape (hexagonal prism)
        # Using polygon with 6 sides
        hex_diameter = 20  # diameter of the circumscribed circle (mm)
        hex_height = 5     # height/thickness of the hexagon (mm)
    
        result = (
            cq.Workplane("XY")
            .polygon(6, hex_diameter)  # 6 sides, diameter of circumscribed circle
            .extrude(hex_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00009823/gpt_generated.stl')
