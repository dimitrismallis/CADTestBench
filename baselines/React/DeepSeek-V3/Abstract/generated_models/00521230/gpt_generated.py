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
        # Create a long thin cylinder
        cylinder_diameter = 10
        cylinder_length = 50
        hole_diameter = cylinder_diameter * 0.5  # 50% of cylinder diameter
    
        # Create the main cylinder
        cylinder = cq.Workplane("XY").cylinder(cylinder_length, cylinder_diameter/2)
    
        # Add holes:
        # 1. Top hole (centered at top)
        top_hole_pos = cylinder_length * 0.8  # 80% up the cylinder
    
        # 2. Bottom holes (symmetrical on opposite sides)
        bottom_hole_pos = cylinder_length * 0.2  # 20% up the cylinder
        bottom_hole_offset = cylinder_diameter * 0.3  # 30% offset from center
    
        # Create the holes
        result = (
            cylinder
            .faces(">Z").workplane()
            .transformed(offset=(0, 0, -top_hole_pos))
            .hole(hole_diameter)
            .faces(">Z").workplane()
            .transformed(offset=(bottom_hole_offset, 0, -bottom_hole_pos))
            .hole(hole_diameter)
            .faces(">Z").workplane()
            .transformed(offset=(-bottom_hole_offset, 0, -bottom_hole_pos))
            .hole(hole_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00521230/gpt_generated.stl')
