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
        # Parameters
        square_size = 50
        base_height = 5
        hole_diameter = 3
        hole_offset = 8  # Distance from corner to hole center
        cylinder_outer_diameter = 20
        cylinder_inner_diameter = 12
        cylinder_height = base_height + 10  # Make it taller to ensure it extends through
    
        # Create square base and extrude it
        result = cq.Workplane("XY").box(square_size, square_size, base_height)
    
        # Create four small holes near corners
        hole_positions = [
            (square_size/2 - hole_offset, square_size/2 - hole_offset),
            (square_size/2 - hole_offset, -square_size/2 + hole_offset),
            (-square_size/2 + hole_offset, square_size/2 - hole_offset),
            (-square_size/2 + hole_offset, -square_size/2 + hole_offset)
        ]
    
        # Move to each position and create a hole
        for pos in hole_positions:
            result = result.faces(">Z").workplane().center(pos[0], pos[1]).hole(hole_diameter)
    
        # Create a hollow cylinder by making a larger cylinder and cutting a smaller one
        # Position it in the center and extending through the base
        cylinder = cq.Workplane("XY").circle(cylinder_outer_diameter/2).extrude(cylinder_height)
        inner_cylinder = cq.Workplane("XY").circle(cylinder_inner_diameter/2).extrude(cylinder_height)
        hollow_cylinder = cylinder.cut(inner_cylinder)
    
        # Position the hollow cylinder so it intersects the square in the middle
        # Move it down so it's centered on the base
        hollow_cylinder = hollow_cylinder.translate((0, 0, -cylinder_height/2 + base_height/2))
    
        # Combine the base with the hollow cylinder
        result = result.union(hollow_cylinder)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00983173/gpt_generated.stl')
