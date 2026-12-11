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
        # Base hexagon
        base_hexagon = cq.Workplane("XY").polygon(6, 20).extrude(5)
    
        # Second smaller hexagon on top, rotated to prevent vertex alignment
        second_hexagon = base_hexagon.faces(">Z").workplane().rotateAboutCenter((0, 0, 1), 30).polygon(6, 15).extrude(3)
    
        # Third smaller hexagon on top, rotated with a different angle
        third_hexagon = second_hexagon.faces(">Z").workplane().rotateAboutCenter((0, 0, 1), 15).polygon(6, 10).extrude(2)
    
        # Triangle on top, rotated with yet another angle
        triangle = third_hexagon.faces(">Z").workplane().rotateAboutCenter((0, 0, 1), 45).polygon(3, 6).extrude(1)
    
        return triangle
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00853706/gpt_generated.stl')
