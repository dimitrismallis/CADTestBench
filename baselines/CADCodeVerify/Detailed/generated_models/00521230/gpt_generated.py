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
        cyl_d = 0.02262
        cyl_h = 0.75
        hole_d = 0.015476
    
        # Offsets from edges for holes (from top and bottom)
        offset_top = 0.004167
        offset_bot1 = 0.123228
        offset_bot2 = 0.06399
    
        # Cylinder (centered at origin)
        cyl = cq.Workplane("XY").cylinder(cyl_h, cyl_d / 2, centered=(True, True, False))
    
        # Calculate Z positions for holes
        z_top = cyl_h - offset_top
        z_bot1 = offset_bot1
        z_bot2 = offset_bot2
    
        # Place holes at 120° intervals around the cylinder
        angles = [0, 120, 240]  # degrees
    
        # Hole positions: (angle, z)
        hole_positions = [
            (angles[0], z_top),    # near top
            (angles[1], z_bot1),   # near bottom
            (angles[2], z_bot2),   # near bottom, closer to center
        ]
    
        # Cut holes
        result = cyl
        for angle_deg, z in hole_positions:
            angle_rad = math.radians(angle_deg)
            # The hole axis passes through the cylinder center, perpendicular to Z
            # Place workplane at (0,0,z), rotate around Z by angle
            wp = (
                cq.Workplane("XY", origin=(0, 0, z))
                .transformed(rotate=(0, angle_deg, 0))
            )
            # Make a through hole (long enough to cut through)
            result = result.cut(
                wp.circle(hole_d / 2).extrude(cyl_d * 2, both=True)
            )
    
        # Rotate cylinder so its axis is along X (instead of Z)
        result = result.rotate((0,0,0), (0,1,0), 90)
        # Translate so the left end is at the origin (optional, for "proper orientation")
        result = result.translate((cyl_h/2, 0, 0))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00521230/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00521230/gpt_generated.step')
