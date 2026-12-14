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
        base = (
            cq.Workplane("XY")
            .polygon(6, 2 * 1.15342)  # diameter = 2 * side length for hexagon
            .extrude(0.249723)
            .faces(">Z").edges().fillet(0.05)
        )
    
        # Second hexagon (rotated 15 degrees and offset)
        second = (
            base.faces(">Z").workplane()
            .transformed(offset=(0.1, 0.1, 0), rotate=(0, 0, 15))
            .polygon(6, 2 * 0.865066)
            .extrude(0.199778)
            .faces(">Z").edges().fillet(0.04)
        )
    
        # Third hexagon (rotated 30 degrees total and offset)
        third = (
            second.faces(">Z").workplane()
            .transformed(offset=(0.08, -0.08, 0), rotate=(0, 0, 30))
            .polygon(6, 2 * 0.576711)
            .extrude(0.099889)
            .faces(">Z").edges().fillet(0.03)
        )
    
        # Triangle (rotated 45 degrees total and offset)
        triangle_side = 0.228054 * math.sqrt(3)
        top = (
            third.faces(">Z").workplane()
            .transformed(offset=(-0.05, 0.05, 0), rotate=(0, 0, 45))
            .polygon(3, triangle_side)
            .extrude(0.079911)
            .faces(">Z").edges().fillet(0.02)
        )
    
        return top
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00853706/gpt_generated.stl')
