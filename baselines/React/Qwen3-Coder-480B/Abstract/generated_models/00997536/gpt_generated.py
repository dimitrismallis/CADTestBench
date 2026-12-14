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
        cylinder_radius = 20
        cylinder_height = 30
        octagon_diameter = 10  # Diameter of the circumscribed circle of the octagon
    
        # Create the main cylinder
        cylinder = cq.Workplane("XY").circle(cylinder_radius).extrude(cylinder_height)
    
        # Create an octagonal hole by sketching a regular octagon and cutting through
        # We'll work on the top face of the cylinder
        result = (cylinder
                  .faces(">Z")  # Select top face
                  .workplane()  # Create workplane on top face
                  .polygon(8, octagon_diameter)  # Create regular octagon
                  .cutThruAll())  # Cut through the entire cylinder
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00997536/gpt_generated.stl')
