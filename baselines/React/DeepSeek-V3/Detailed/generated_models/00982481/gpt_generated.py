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
        # Create base cylinder with radius instead of diameter
        base_cylinder = (
            cq.Workplane("XY")
            .cylinder(height=0.681818, radius=0.681818/2)
        )
    
        # Create larger circle on top and extrude
        final_result = (
            base_cylinder
            .faces(">Z").workplane()
            .circle(1.5/2)  # radius = diameter/2
            .extrude(0.252273)
        )
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00982481/gpt_generated.stl')
