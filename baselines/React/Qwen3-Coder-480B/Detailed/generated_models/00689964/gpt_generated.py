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
        hex_side_length = 0.61859
        # For a regular hexagon, distance across flats = side_length * sqrt(3)
        hex_diameter = hex_side_length * math.sqrt(3)
        hex_height = 0.214286
        circle_diameter = 0.321427
        circle_radius = circle_diameter / 2
        bolt_height = 0.75025
    
        # Create hexagonal head using fluent API
        head = cq.Workplane("XY").polygon(6, hex_diameter).extrude(hex_height)
    
        # Create bolt (cylinder) in the center, starting from the top of the head
        bolt = cq.Workplane("XY").workplane(offset=hex_height).circle(circle_radius).extrude(bolt_height)
    
        # Combine head and bolt
        result = head.union(bolt)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00689964/gpt_generated.stl')
