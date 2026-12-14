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
        diameter = 30
        height = diameter * 2  # twice the diameter
    
        # Create the cylinder
        cylinder = cq.Workplane("XY").cylinder(height, diameter/2)
    
        # Create a cutting tool to slice the cylinder in half at an angle
        # A large box rotated 45 degrees will cut it diagonally
        slice_tool = cq.Workplane("XY", origin=(0, 0, height/2)).transformed(
            rotate=(45, 0, 0)  # 45-degree angle cut
        ).box(diameter*3, diameter*3, height*2)
    
        # Perform the angled slice cut
        sliced_cylinder = cylinder.cut(slice_tool)
    
        # To remove 1/3 of the material from the remaining part,
        # we'll cut out a shape that represents 1/3 of the volume
        # We'll use a box positioned to remove material from the top portion
        removal_height = height * 0.33  # Approximately 1/3 of the height
        removal_tool = cq.Workplane("XY", origin=(0, 0, height - removal_height/2)).box(
            diameter*1.5, diameter*1.5, removal_height
        )
    
        # Remove 1/3 of the material
        final_result = sliced_cylinder.cut(removal_tool)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00036518/gpt_generated.stl')
