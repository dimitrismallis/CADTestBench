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
        # Define trapezoid dimensions
        base_width = 10  # mm
        top_width = 6    # mm
        height = 8       # mm
        extrude_depth = 15  # mm
    
        # Create a trapezoidal sketch
        # trapezoid(width, height, top_width) - creates isosceles trapezoid
        s = cq.Sketch().trapezoid(base_width, height, top_width)
    
        # Extrude the trapezoid to create a prism
        result = cq.Workplane("XY").placeSketch(s).extrude(extrude_depth)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00675952/gpt_generated.stl')
