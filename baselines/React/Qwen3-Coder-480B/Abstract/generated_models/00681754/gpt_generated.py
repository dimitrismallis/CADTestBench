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
        length = 40.0
        width = 30.0
        base_height = 10.0
        cylinder_diameter = length / 4.0  # 1/4th of the length
        cylinder_height = 15.0
    
        # Create rectangular base
        base = cq.Workplane("XY").box(length, width, base_height)
    
        # Add cylinder on top
        result = (base.faces(">Z")                    # Select top face
                  .workplane()                        # Create workplane on top face
                  .circle(cylinder_diameter/2.0)      # Draw circle at center
                  .extrude(cylinder_height))          # Extrude upward
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00681754/gpt_generated.stl')
