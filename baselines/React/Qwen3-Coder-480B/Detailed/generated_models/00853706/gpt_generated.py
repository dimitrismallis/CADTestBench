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
        hex1_side = 1.15342
        hex1_height = 0.249723
    
        hex2_side = 0.865066
        hex2_height = 0.199778
        hex2_rotation = 30  # Rotate to avoid vertex alignment
    
        hex3_side = 0.576711
        hex3_height = 0.099889
        hex3_rotation = 15  # Different rotation
    
        # Triangle parameters
        triangle_radius = 0.228054  # Effective radius
        triangle_side = triangle_radius * math.sqrt(3)  # Side length of equilateral triangle
        triangle_height = 0.079911
        triangle_rotation = 45  # Different rotation
    
        # Start with the first hexagon
        result = cq.Workplane("XY").polygon(6, hex1_side * 2).extrude(hex1_height)
    
        # Add the second hexagon on top, rotated
        result = (result.faces(">Z").workplane()
                  .transformed(rotate=(0, 0, hex2_rotation))
                  .polygon(6, hex2_side * 2)
                  .extrude(hex2_height))
    
        # Add the third hexagon on top, rotated differently
        result = (result.faces(">Z").workplane()
                  .transformed(rotate=(0, 0, hex3_rotation))
                  .polygon(6, hex3_side * 2)
                  .extrude(hex3_height))
    
        # Add the triangle on top, rotated again
        result = (result.faces(">Z").workplane()
                  .transformed(rotate=(0, 0, triangle_rotation))
                  .polygon(3, triangle_side * 2)  # Triangle with 3 sides
                  .extrude(triangle_height))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00853706/gpt_generated.stl')
