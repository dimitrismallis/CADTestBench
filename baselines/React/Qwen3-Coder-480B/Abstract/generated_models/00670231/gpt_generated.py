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
        length = 50.0
        width = 30.0
        height = 10.0
        hole_diameter = 8.0
        hole_offset = -5.0  # Negative value moves hole to the left
    
        # Create rectangle and extrude
        result = (
            cq.Workplane("XY")
            .rect(length, width)
            .extrude(height)
        )
    
        # Add hole slightly closer to the left side
        result = (
            result
            .faces(">Z")  # Select top face
            .workplane()  # Create workplane on top face
            .center(hole_offset, 0)  # Move center slightly to the left
            .hole(hole_diameter)  # Create hole
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00670231/gpt_generated.stl')
