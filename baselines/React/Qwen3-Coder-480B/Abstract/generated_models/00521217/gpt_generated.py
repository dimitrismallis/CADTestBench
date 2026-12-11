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
        large_diameter = 20.0
        large_length = 10.0
        small_diameter = large_diameter / 2
        small_length = large_length * 5
    
        # Create the large cylinder by extruding a circle
        large_cylinder = cq.Workplane("XY").circle(large_diameter/2).extrude(large_length)
    
        # Create the small cylinder on the bottom of the first cylinder
        # Move workplane to the bottom face of the large cylinder
        small_cylinder = (
            large_cylinder
            .faces("<Z")  # Select the bottom face
            .workplane()  # Create workplane on that face
            .circle(small_diameter/2)  # Draw circle for small cylinder
            .extrude(-small_length)  # Extrude downward (negative direction)
        )
    
        return small_cylinder
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00521217/gpt_generated.stl')
