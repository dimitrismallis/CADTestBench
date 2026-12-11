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
        base_radius = 10.0
        extrude_height = 2.0
        hole_radius = base_radius / 2.0
    
        # Create the base circular object
        result = (
            cq.Workplane("XY")
            .circle(base_radius)
            .extrude(extrude_height)
            .faces(">Z")
            .workplane()
            .hole(hole_radius * 2)  # hole() takes diameter, not radius
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00670817/gpt_generated.stl')
