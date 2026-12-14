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
        # Create a rectangular prism
        length = 100
        width = 20
        height = 10
    
        # Start with a box
        result = cq.Workplane("XY").box(length, width, height)
    
        # Create a semi-circle cut along the length
        semi_circle_radius = width / 2
    
        # Create a semi-circle on the end face and cut through
        result = (result
                  .faces(">X")  # Select the face at the positive X end
                  .workplane(centerOption="CenterOfMass")
                  .center(0, 0)
                  .moveTo(0, -semi_circle_radius)
                  .threePointArc((semi_circle_radius, 0), (0, semi_circle_radius))
                  .close()  # Close the wire
                  .cutThruAll()  # Cut through the entire part
                  )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00006892/gpt_generated.stl')
