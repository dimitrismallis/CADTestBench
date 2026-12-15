import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_sector_sketch(radius, angle_deg):
        """Create a minor sector of a circle as a closed wire."""
        angle_rad = math.radians(angle_deg)
        # Start at (r, 0)
        points = [(radius, 0)]
        # Arc points: use a few points for smoothness
        n_arc = max(8, int(angle_deg // 5))
        for i in range(1, n_arc + 1):
            theta = i * angle_rad / n_arc
            x = radius * math.cos(theta)
            y = radius * math.sin(theta)
            points.append((x, y))
        # Close sector to origin
        points.append((0, 0))
        points.append((radius, 0))
        return points
    
    def create_cad() -> cq.Workplane:
        # Parameters
        outer_radius = 30
        inner_radius = 27
        thickness = 10
        angle_deg = 60
    
        # Outer sector
        outer_points = create_sector_sketch(outer_radius, angle_deg)
        outer_sector = (
            cq.Workplane("XY")
            .polyline(outer_points)
            .close()
            .extrude(thickness)
        )
    
        # Inner sector (for cutout)
        inner_points = create_sector_sketch(inner_radius, angle_deg)
        # Place on top face, so cut goes all the way through
        cutout = (
            cq.Workplane("XY")
            .polyline(inner_points)
            .close()
            .extrude(thickness + 1)  # +1 to ensure full cut
        )
    
        # Subtract inner sector from outer
        result = outer_sector.cut(cutout)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00684841/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00684841/gpt_generated.step')
