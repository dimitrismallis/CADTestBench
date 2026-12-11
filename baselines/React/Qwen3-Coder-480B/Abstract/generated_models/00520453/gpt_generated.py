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
        # Create a sketch for the isosceles triangle
        s = cq.Sketch()
    
        # Define an isosceles triangle with base 10 and height 5
        # Start at left base point (-5, 0)
        # Line to right base point (5, 0) 
        # Line to apex (0, 5)
        # Close back to start
        s = s.segment((-5, 0), (5, 0)).segment((5, 0), (0, 5)).segment((0, 5), (-5, 0)).assemble()
    
        # Create the extruded solid
        result = cq.Workplane("XY").placeSketch(s).extrude(20)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00520453/gpt_generated.stl')
