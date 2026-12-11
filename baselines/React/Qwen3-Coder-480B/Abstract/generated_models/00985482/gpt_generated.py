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
        base_width = 30
        top_width = 20
        height = 15
        thickness = 8
    
        # Calculate hole dimensions (80% of outer dimensions)
        hole_base_width = base_width * 0.8
        hole_top_width = top_width * 0.8
        hole_height = height * 0.8
    
        # Create the outer trapezoid using the fluent API
        result = (
            cq.Workplane("XY")
            .moveTo(-base_width/2, -height/2)
            .lineTo(-top_width/2, height/2)
            .lineTo(top_width/2, height/2)
            .lineTo(base_width/2, -height/2)
            .close()
            .extrude(thickness)
        )
    
        # Create the inner trapezoid hole and cut it through all
        result = (
            result
            .faces(">Z")
            .workplane()
            .moveTo(-hole_base_width/2, -hole_height/2)
            .lineTo(-hole_top_width/2, hole_height/2)
            .lineTo(hole_top_width/2, hole_height/2)
            .lineTo(hole_base_width/2, -hole_height/2)
            .close()
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00985482/gpt_generated.stl')
