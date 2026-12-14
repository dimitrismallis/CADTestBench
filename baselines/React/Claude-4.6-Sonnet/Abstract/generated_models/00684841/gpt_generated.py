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
        outer_radius = 30.0
        inner_radius = 22.0   # marginally smaller radius for cutout
        height = 15.0
        sector_angle = 60.0   # degrees
    
        angle_rad = math.radians(sector_angle)
    
        # Outer sector points
        # Sector centered at origin, spanning from 0 to sector_angle
        ox1 = outer_radius * math.cos(0)
        oy1 = outer_radius * math.sin(0)
        ox2 = outer_radius * math.cos(angle_rad)
        oy2 = outer_radius * math.sin(angle_rad)
    
        # Midpoint of arc for threePointArc
        mid_angle = angle_rad / 2
        omx = outer_radius * math.cos(mid_angle)
        omy = outer_radius * math.sin(mid_angle)
    
        # Create the outer sector sketch and extrude
        outer_sector = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(ox1, oy1)
            .threePointArc((omx, omy), (ox2, oy2))
            .lineTo(0, 0)
            .close()
            .extrude(height)
        )
    
        # Inner sector points (slightly smaller radius)
        ix1 = inner_radius * math.cos(0)
        iy1 = inner_radius * math.sin(0)
        ix2 = inner_radius * math.cos(angle_rad)
        iy2 = inner_radius * math.sin(angle_rad)
    
        # Midpoint of inner arc
        imx = inner_radius * math.cos(mid_angle)
        imy = inner_radius * math.sin(mid_angle)
    
        # Create the inner sector sketch on the top face and cut downward
        result = (
            outer_sector
            .faces(">Z")
            .workplane()
            .moveTo(0, 0)
            .lineTo(ix1, iy1)
            .threePointArc((imx, imy), (ix2, iy2))
            .lineTo(0, 0)
            .close()
            .cutBlind(-height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00684841/gpt_generated.stl')
