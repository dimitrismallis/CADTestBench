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
        width = 20  # Width of horizontal section
        height = 10  # Height/thickness of horizontal section
        leg_height = 50  # Height of the legs
        leg_width = 2 * height  # Twice the height = 20mm
        hole_diameter = 10
    
        # Create the U-shaped profile using 3D operations
        # Main outer rectangular solid
        outer_solid = cq.Workplane("XY").rect(width, height + leg_height).extrude(height)
    
        # Inner rectangular solid to cut out (forming the U shape)
        inner_solid = cq.Workplane("XY").rect(width - 2*leg_width, leg_height).extrude(height).translate((0, -height/2 - leg_height/2, 0))
    
        # Create U-shape by cutting inner solid from outer solid
        table = outer_solid.cut(inner_solid)
    
        # Position correctly (horizontal surface at Z=0, legs pointing down)
        table = table.translate((0, 0, height/2))
    
        # Create a hole through the center of the horizontal surface
        table = table.faces(">Z").workplane().hole(hole_diameter)
    
        return table
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00996001/gpt_generated.stl')
