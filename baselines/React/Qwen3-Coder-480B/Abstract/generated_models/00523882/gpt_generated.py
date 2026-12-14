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
        # First trapezoid (main body)
        base1_1 = 20  # Length of bottom base
        base2_1 = 10  # Length of top base
        height1 = 15  # Height of trapezoid
        extrude1 = 30  # Extrusion depth
    
        # Second trapezoid (attached to side, larger but less extruded)
        base1_2 = 25  # Length of bottom base
        base2_2 = 15  # Length of top base
        height2 = 18  # Height of trapezoid
        extrude2 = 10  # Extrusion depth (less than first)
    
        # Create first trapezoid sketch (right trapezoid with right angle at bottom left)
        s1 = cq.Sketch().polygon([
            (0, 0),  # Bottom left (right angle)
            (base1_1, 0),  # Bottom right
            (base2_1, height1),  # Top right
            (0, height1)  # Top left
        ])
    
        # Extrude first trapezoid to create the main body
        part1 = cq.Workplane("XY").placeSketch(s1).extrude(extrude1)
    
        # Create second trapezoid sketch (larger)
        s2 = cq.Sketch().polygon([
            (0, 0),  # Bottom left (right angle)
            (base1_2, 0),  # Bottom right
            (base2_2, height2),  # Top right
            (0, height2)  # Top left
        ])
    
        # Attach second trapezoid to the right side face of the first shape
        # Select the right face of the first part and create a workplane on it
        # Then place the sketch and extrude
        result = part1.faces(">X").workplane().placeSketch(s2).extrude(extrude2)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00523882/gpt_generated.stl')
