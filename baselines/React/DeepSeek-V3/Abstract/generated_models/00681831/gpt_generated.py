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
        cylinder_radius = 20
        cylinder_height = 15
        sector_angle = 30  # degrees
        sector_depth = 10  # depth of trapezoidal cut
    
        # Create base cylinder
        base = cq.Workplane("XY").circle(cylinder_radius).extrude(cylinder_height)
    
        # Calculate trapezium points for sector cutout
        outer_radius = cylinder_radius
        inner_radius = cylinder_radius - sector_depth
        angle_rad = math.radians(sector_angle/2)
    
        # Create sector-shaped trapezium
        sector = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(outer_radius * math.sin(angle_rad), outer_radius * math.cos(angle_rad))
            .lineTo(inner_radius * math.sin(angle_rad), inner_radius * math.cos(angle_rad))
            .lineTo(-inner_radius * math.sin(angle_rad), inner_radius * math.cos(angle_rad))
            .lineTo(-outer_radius * math.sin(angle_rad), outer_radius * math.cos(angle_rad))
            .close()
            .extrude(cylinder_height)  # Extrude through entire height
        )
    
        # Cut sector from cylinder
        result = base.cut(sector)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00681831/gpt_generated.stl')
