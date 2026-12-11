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
        # Cylinder dimensions
        cyl_radius = 5      # mm radius (diameter = 10mm)
        cyl_height = 100    # mm height (long and thin)
    
        # Hole diameter slightly smaller than cylinder diameter
        hole_diameter = 8   # mm (cylinder diameter is 10mm)
    
        # Create the main cylinder centered at origin
        cylinder = cq.Workplane("XY").cylinder(cyl_height, cyl_radius)
    
        # Hole positions along Z axis (cylinder centered at z=0, so z ranges from -50 to +50)
        # Top hole: near the top
        z_top = 44          # near top (z=50 is the very top)
    
        # Bottom holes: near the bottom
        z_bottom_1 = -44    # near bottom
        z_bottom_2 = -38    # slightly closer to center than z_bottom_1
    
        # Drill holes through the cylinder along the X axis
        # Use a YZ plane (normal = X axis) at each Z height to cut holes
    
        # Top hole
        hole_plane_top = cq.Workplane(
            cq.Plane(origin=(0, 0, z_top), xDir=(0, 1, 0), normal=(1, 0, 0))
        )
        result = cylinder.cut(hole_plane_top.circle(hole_diameter / 2).extrude(cyl_radius * 2 + 10, both=True))
    
        # Bottom hole 1
        hole_plane_b1 = cq.Workplane(
            cq.Plane(origin=(0, 0, z_bottom_1), xDir=(0, 1, 0), normal=(1, 0, 0))
        )
        result = result.cut(hole_plane_b1.circle(hole_diameter / 2).extrude(cyl_radius * 2 + 10, both=True))
    
        # Bottom hole 2 (slightly closer to center)
        hole_plane_b2 = cq.Workplane(
            cq.Plane(origin=(0, 0, z_bottom_2), xDir=(0, 1, 0), normal=(1, 0, 0))
        )
        result = result.cut(hole_plane_b2.circle(hole_diameter / 2).extrude(cyl_radius * 2 + 10, both=True))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00521230/gpt_generated.stl')
