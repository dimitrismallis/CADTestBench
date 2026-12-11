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
        # Create main cylinder (40mm diameter, 40mm tall)
        cylinder = cq.Workplane("XY").cylinder(40, 20)  # height=40mm, radius=20mm
    
        # Create wedge-shaped cutter (20mm wide, 10mm tall, 20mm deep)
        cutter = (cq.Workplane("XY")
                  .workplane(offset=30)  # position at top of cylinder
                  .transformed(rotate=(45, 0, 0))  # angle the cutter
                  .box(20, 20, 20, centered=(True, True, False))  # 1/4th size
                 )
    
        # Cut the wedge from the cylinder
        result = cylinder.cut(cutter)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00001615/gpt_generated.stl')
