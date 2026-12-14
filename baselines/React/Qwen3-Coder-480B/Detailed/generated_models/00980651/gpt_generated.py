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
        # Create hexagon with side length 1.47802 and extrude to height 0.5
        # For a regular hexagon, the circumradius equals the side length
        hexagon = cq.Workplane("XY").polygon(6, 1.47802).extrude(0.5)
    
        # Create cylinder with diameter 1.2 (radius 0.6) and height 0.25
        cylinder = cq.Workplane("XY").circle(0.6).extrude(0.25).translate((0, 0, 0.5))
    
        # Combine both shapes
        result = hexagon.add(cylinder)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00980651/gpt_generated.stl')
