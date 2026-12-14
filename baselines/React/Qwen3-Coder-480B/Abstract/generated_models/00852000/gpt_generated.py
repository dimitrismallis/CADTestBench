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
        base_size = 50.0
        base_height = 20.0
        wall_thickness = 5.0
    
        # Small central cylinder parameters
        center_cylinder_diameter = 10.0
        center_cylinder_height = 15.0
    
        # Corner cylinder parameters
        corner_cylinder_diameter = 6.0
        corner_cylinder_height = 12.0
        corner_offset = base_size/2 - 8.0  # Offset from center to position near corners
    
        # Step 1: Create square base and extrude it
        base = cq.Workplane("XY").box(base_size, base_size, base_height, centered=(True, True, False))
    
        # Step 2: Hollow out the inside to create a shell (keeping top face)
        shell = base.faces(">Z").shell(-wall_thickness)
    
        # Step 3: Create small circle extruded from bottom (centered)
        # Positioned at the bottom, extending upward
        center_cylinder = (
            cq.Workplane("XY", origin=(0, 0, 0))
            .circle(center_cylinder_diameter/2)
            .extrude(center_cylinder_height)
        )
    
        # Step 4: Create four smaller circles near the corners on top surface
        # Positioned on the top surface, extending upward but kept within original height
        # We'll create them starting from the top surface going downward to stay within bounds
        corner_cylinders = (
            cq.Workplane("XY", origin=(0, 0, base_height - corner_cylinder_height))
            .pushPoints([
                (corner_offset, corner_offset),
                (-corner_offset, corner_offset),
                (corner_offset, -corner_offset),
                (-corner_offset, -corner_offset)
            ])
            .circle(corner_cylinder_diameter/2)
            .extrude(corner_cylinder_height)
        )
    
        # Combine all parts
        result = shell.union(center_cylinder).union(corner_cylinders)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00852000/gpt_generated.stl')
