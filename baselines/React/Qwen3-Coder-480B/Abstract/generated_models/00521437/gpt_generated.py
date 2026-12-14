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
        # Define dimensions
        base_width = 100
        base_height = 10
        base_thickness = 5
    
        hole_width = 30
        hole_height = 4
        hole_spacing = 20  # Spacing between holes
    
        # Create base rectangle and extrude
        base = cq.Workplane("XY").rect(base_width, base_height).extrude(base_thickness)
    
        # Create holes - position them symmetrically
        # We'll create a workplane on top of the base and then create the holes
        result = (base
                  .faces(">Z")  # Select top face
                  .workplane()  # Create workplane on top face
                  .rarray(hole_width + hole_spacing, 1, 2, 1)  # Create array of 2 holes
                  .rect(hole_width, hole_height)
                  .cutThruAll())  # Cut through the entire base to create holes
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00521437/gpt_generated.stl')
