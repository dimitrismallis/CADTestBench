import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def sector_wire(radius, angle_deg=30, center=(0,0)):
        """
        Create a wire for a sector of a circle on the XZ plane.
        angle_deg: sector angle in degrees (minor sector)
        center: (x, z) tuple for sector center
        """
        angle_rad = math.radians(angle_deg)
        # Start at (r, 0)
        x0, z0 = center[0] + radius, center[1]
        # End at (r*cos(angle), r*sin(angle))
        x1 = center[0] + radius * math.cos(angle_rad), center[1] + radius * math.sin(angle_rad)
        # Build sector wire on XZ plane
        wp = cq.Workplane("XZ", origin=(0,0,0))
        wire = (
            wp.moveTo(x0, z0)
            .threePointArc(
                (center[0] + radius * math.cos(angle_rad/2), center[1] + radius * math.sin(angle_rad/2)),
                x1
            )
            .lineTo(center[0], center[1])
            .close()
        )
        return wire
    
    def create_cad() -> cq.Workplane:
        # Parameters
        outer_radius = 0.18
        inner_radius = 0.179  # Slightly smaller for hollow
        sector_angle = 30     # degrees, minor sector
        sector_center = (0, 0)
        # Sweep path: rectangle on XY, centered at (-0.00375, 0)
        rect_w = 0.0075
        rect_h = 0.750037
        rect_center = (-0.00375, 0)
    
        # 1. Outer sector profile (on XZ)
        outer_sector = sector_wire(outer_radius, sector_angle, sector_center)
        # 2. Path: rectangle wire on XY, centered at (-0.00375, 0)
        path = (
            cq.Workplane("XY", origin=(rect_center[0], rect_center[1], 0))
            .rect(rect_w, rect_h)
        )
        # 3. Sweep outer sector along path
        outer_solid = outer_sector.sweep(path.wires().val(), isFrenet=True)
    
        # 4. Inner sector profile (on XZ)
        inner_sector = sector_wire(inner_radius, sector_angle, sector_center)
        # 5. Sweep inner sector along same path
        inner_solid = inner_sector.sweep(path.wires().val(), isFrenet=True)
    
        # 6. Subtract inner from outer to make hollow sector
        hollow_sector = outer_solid.cut(inner_solid)
    
        # 7. Transform: translate and rotate
        result = (
            hollow_sector
            .translate((0.180047, -0.375015, 0))
            .rotate((0,0,0), (0,0,1), 180)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00684841/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00684841/gpt_generated.step')
