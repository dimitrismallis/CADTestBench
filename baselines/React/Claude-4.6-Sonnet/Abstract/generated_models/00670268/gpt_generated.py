import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters for the main (first) cylinder
        main_height = 80
        main_radius = 20  # diameter = 40
    
        # Parameters for the second cylinder (1/8th height, 1/4th diameter of first)
        second_height = main_height / 8   # = 10
        second_diameter = (main_radius * 2) / 4  # = 10, radius = 5
        second_radius = second_diameter / 2
    
        # Parameters for the third cylinder (2x height, 1/2 diameter of second)
        third_height = second_height * 2   # = 20
        third_diameter = second_diameter / 2  # = 5, radius = 2.5
        third_radius = third_diameter / 2
    
        # Offset for "slightly below center" on the base face
        # The base face is circular; "slightly below center" means offset in -Y
        offset_y = -main_radius * 0.3  # 30% of radius downward
    
        # Create the main cylinder centered at origin, axis along Z
        main_cyl = cq.Workplane("XY").cylinder(main_height, main_radius)
    
        # The top face of the main cylinder is at Z = main_height/2 = 40
        top_z = main_height / 2
    
        # Second cylinder: protrudes from top face, center offset slightly below (in -Y)
        # It sits on top of the main cylinder, so its base is at Z=top_z
        # Center of second cylinder at (0, offset_y, top_z + second_height/2)
        second_cyl_center_z = top_z + second_height / 2
    
        second_cyl = (
            cq.Workplane("XY")
            .transformed(offset=cq.Vector(0, offset_y, second_cyl_center_z))
            .cylinder(second_height, second_radius)
        )
    
        # Third cylinder: concentric with second, protrudes outward from second
        # Base of third cylinder at Z = top_z + second_height
        # Center at (0, offset_y, top_z + second_height + third_height/2)
        third_cyl_center_z = top_z + second_height + third_height / 2
    
        third_cyl = (
            cq.Workplane("XY")
            .transformed(offset=cq.Vector(0, offset_y, third_cyl_center_z))
            .cylinder(third_height, third_radius)
        )
    
        # Combine all three cylinders
        result = main_cyl.union(second_cyl).union(third_cyl)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00670268/gpt_generated.stl')
