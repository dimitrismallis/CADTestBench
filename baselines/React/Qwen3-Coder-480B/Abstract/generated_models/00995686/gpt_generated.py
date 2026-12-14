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
        outer_radius = 20.0
        inner_radius = 15.0
        height = 50.0
        sector_angle = 60.0  # degrees to remove
    
        # Create the outer cylinder
        outer_cylinder = cq.Workplane("XY").cylinder(height, outer_radius)
    
        # Create the inner cylinder (hole)
        inner_cylinder = cq.Workplane("XY").cylinder(height, inner_radius)
    
        # Create hollow pipe by subtracting inner from outer
        pipe = outer_cylinder.cut(inner_cylinder)
    
        # Create a wedge to cut out the sector
        # We'll create a 2D profile and extrude it
        extension_factor = 1.5  # Extend beyond the pipe
        extended_radius = outer_radius * extension_factor
        extended_height = height * extension_factor
    
        # Convert angle to radians
        half_angle_rad = math.radians(sector_angle / 2)
    
        # Create points for the wedge profile
        points = [
            (0, 0),
            (extended_radius * math.cos(half_angle_rad), extended_radius * math.sin(half_angle_rad)),
            (extended_radius * math.cos(-half_angle_rad), extended_radius * math.sin(-half_angle_rad))
        ]
    
        # Create the wedge profile and extrude
        wedge = (
            cq.Workplane("XY")
            .moveTo(points[0][0], points[0][1])
            .lineTo(points[1][0], points[1][1])
            .lineTo(points[2][0], points[2][1])
            .close()
            .extrude(extended_height)
            .translate((0, 0, -extended_height/2 + height/2))  # Center vertically
        )
    
        # Cut the wedge from the pipe
        open_pipe = pipe.cut(wedge)
    
        return open_pipe
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00995686/gpt_generated.stl')
