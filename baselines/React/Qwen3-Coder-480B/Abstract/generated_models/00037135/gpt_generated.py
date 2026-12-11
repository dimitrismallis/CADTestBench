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
        # Define dimensions for the 'h' shape
        leg_height = 40
        leg_width = 5
        crossbar_height = 20  # Height where crossbar is located
        crossbar_width = 30
        thickness = 10  # Extrusion thickness
    
        # Create a new workplane
        wp = cq.Workplane("XY")
    
        # Create the 'h' shape by adding three rectangles to the same workplane
        # We'll use pushPoints to position each rectangle
        h_shape = (
            wp
            .pushPoints([(-crossbar_width/2 + leg_width/2, 0)])  # Left leg position
            .rect(leg_width, leg_height)
            .pushPoints([(crossbar_width/2 - leg_width/2, 0)])   # Right leg position
            .rect(leg_width, leg_height)
            .pushPoints([(0, crossbar_height - leg_height/2)])   # Crossbar position
            .rect(crossbar_width, leg_width)
            .extrude(thickness)
        )
    
        return h_shape
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00037135/gpt_generated.stl')
