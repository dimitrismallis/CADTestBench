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
        # Parameters
        hex_diameter = 20   # Diameter of the circumscribed circle of the hexagon
        shaft_radius = 3    # Radius of the screw shaft
        head_height = 5     # Height of the hexagonal head
        shaft_length = 20   # Length of the screw shaft
    
        # Create the hexagonal head using the polygon method directly in Workplane
        result = cq.Workplane("XY").polygon(6, hex_diameter).extrude(head_height)
    
        # Add the cylindrical shaft extending from the center of the hex head
        result = result.faces(">Z").workplane().circle(shaft_radius).extrude(shaft_length)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00689964/gpt_generated.stl')
