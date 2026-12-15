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
        # Define parameters in inches
        square_size = 1.3125
        square_height = 0.0625
        hole_diameter = 0.05
        hole_offset = 0.05  # Distance from corner to hole center
    
        cylinder_od = 1.0
        cylinder_id = 0.9375
        cylinder_height = 0.6875
    
        z_translation = 0.03125
    
        # Create the square base
        result = cq.Workplane("XY").box(square_size, square_size, square_height)
    
        # Create four holes near corners
        # Positions relative to center of the top face
        hole_positions = [
            (square_size/2 - hole_offset, square_size/2 - hole_offset),   # Top-right
            (-(square_size/2 - hole_offset), square_size/2 - hole_offset), # Top-left
            (square_size/2 - hole_offset, -(square_size/2 - hole_offset)), # Bottom-right
            (-(square_size/2 - hole_offset), -(square_size/2 - hole_offset)) # Bottom-left
        ]
    
        # Move to each position and create hole
        for pos in hole_positions:
            result = result.faces(">Z").workplane().center(pos[0], pos[1]).hole(hole_diameter)
    
        # Create hollow cylinder
        # First create outer cylinder
        outer_cylinder = cq.Workplane("XY").circle(cylinder_od/2).extrude(cylinder_height)
        # Then create inner cylinder to subtract
        inner_cylinder = cq.Workplane("XY").circle(cylinder_id/2).extrude(cylinder_height)
        # Create hollow cylinder by cutting inner from outer
        hollow_cylinder = outer_cylinder.cut(inner_cylinder)
    
        # Position cylinder in the center and extending through the square
        # The square goes from -square_height/2 to +square_height/2 in Z
        # We want the cylinder centered on the square
        cylinder_z_offset = 0  # Already centered since both are centered at origin
        hollow_cylinder = hollow_cylinder.translate((0, 0, cylinder_z_offset))
    
        # Combine the cylinder with the base
        result = result.union(hollow_cylinder)
    
        # Translate the entire assembly
        result = result.translate((0, 0, z_translation))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00983173/gpt_generated.stl')
