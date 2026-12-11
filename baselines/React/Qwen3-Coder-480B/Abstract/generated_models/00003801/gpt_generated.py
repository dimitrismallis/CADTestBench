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
        # Create an annulus by making a circle and cutting a smaller circle from its center
        outer_radius = 10.0
        inner_radius = 5.0
        extrude_height = 2.0
    
        # Create the annulus shape and extrude it
        result = (cq.Workplane("XY")
                  .circle(outer_radius)      # Create outer circle
                  .circle(inner_radius)      # Create inner circle (this will be subtracted)
                  .extrude(extrude_height))  # Extrude the annulus into 3D
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00003801/gpt_generated.stl')
