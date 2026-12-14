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
        base = 0.3
        top = 0.225
        height = 0.1875
        extrusion_length = 0.75
    
        # Create the trapezoid sketch directly using trapezoid() method
        trapezoid = (
            cq.Sketch()
            .trapezoid(base, height, 90)  # 90° angle creates isosceles trapezoid
        )
    
        # Extrude the sketch to create the prism
        prism = (
            cq.Workplane("XY")
            .placeSketch(trapezoid)
            .extrude(extrusion_length)
        )
    
        return prism
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00998283/gpt_generated.stl')
