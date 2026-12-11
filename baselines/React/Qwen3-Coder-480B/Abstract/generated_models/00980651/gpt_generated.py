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
        # Define parameters
        hex_radius = 10  # Radius of the hexagon (vertex to center distance)
        hex_height = 10  # Height of the hexagon extrusion
        # For a hexagon with radius 10, inscribed circle radius is 10 * cos(30°) = 8.66
        cyl_radius = 8.5   # Radius of the cylinder (slightly smaller than inscribed circle)
        cyl_height = hex_height / 2  # Half the height of the hexagon
    
        # Create hexagon and extrude it
        hexagon = cq.Workplane("XY").polygon(6, hex_radius).extrude(hex_height)
    
        # Create cylinder and position it on top of the hexagon
        # The cylinder needs to be positioned at the top of the hexagon (at height=hex_height)
        cylinder = cq.Workplane("XY").circle(cyl_radius).extrude(cyl_height).translate((0, 0, hex_height))
    
        # Combine both shapes
        result = hexagon.add(cylinder)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00980651/gpt_generated.stl')
