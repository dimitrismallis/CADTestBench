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
        cyl1_diameter = 20
        cyl1_height = 30
    
        cyl2_diameter = 10
        cyl2_height = cyl1_height
    
        cyl3_diameter = 30
        cyl3_height = 15
    
        hole_diameter = 3
    
        # Create first cylinder (centered at origin, extends in +Z)
        cyl1 = cq.Workplane("XY").circle(cyl1_diameter/2).extrude(cyl1_height)
    
        # Create second cylinder attached to the base of first cylinder (extends in -Z)
        cyl2 = cq.Workplane("XY").circle(cyl2_diameter/2).extrude(cyl2_height)
        cyl2 = cyl2.translate((0, 0, -cyl2_height))
    
        # Create third cylinder attached to the other base of the second cylinder (extends further in -Z)
        cyl3 = cq.Workplane("XY").circle(cyl3_diameter/2).extrude(cyl3_height)
        cyl3 = cyl3.translate((0, 0, -cyl2_height - cyl3_height))
    
        # Union all three cylinders
        result = cyl1.union(cyl2).union(cyl3)
    
        # Calculate total height and position for the hole
        total_height = cyl1_height + cyl2_height + cyl3_height  # 30 + 30 + 15 = 75
        # Hole needs to span from Z = -cyl2_height - cyl3_height to Z = cyl1_height
        # That's from Z = -45 to Z = 30
        # So we center it at Z = (-45 + 30) / 2 = -7.5
        # And make it total_height = 75 long
    
        hole = cq.Workplane("XY").circle(hole_diameter/2).extrude(total_height)
        hole = hole.translate((0, 0, -cyl2_height - cyl3_height + (total_height/2)))
    
        # Cut the hole from the combined shape
        result = result.cut(hole)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00003763/gpt_generated.stl')
