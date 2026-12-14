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
        base_length = 50.0
        base_width = 30.0
        base_height = 5.0
    
        reduced_width = 20.0  # Smaller width for second rectangle (narrower on sides)
        second_height = 5.0
    
        trapezoid_top_width = 35.0  # Wider than second rectangle
        trapezoid_bottom_width = reduced_width  # Match second rectangle width
        trapezoid_height = 10.0
    
        # Step 1: Create base rectangle and extrude it
        base = cq.Workplane("XY").box(base_length, base_width, base_height)
    
        # Step 2: Create second rectangle on top with reduced width
        # Position workplane on top of base
        second_rect = (base.faces(">Z").workplane()
                       .box(base_length, reduced_width, second_height, centered=(True, True, False)))
    
        # Combine first and second parts
        combined = base.union(second_rect)
    
        # Step 3: Create trapezoid on top using loft
        # Bottom of trapezoid matches second rectangle width
        # Top of trapezoid is wider
        trapezoid = (combined.faces(">Z").workplane()
                     .rect(base_length, trapezoid_bottom_width)
                     .workplane(offset=trapezoid_height)
                     .rect(base_length, trapezoid_top_width)
                     .loft())
    
        final_result = combined.union(trapezoid)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00009843/gpt_generated.stl')
