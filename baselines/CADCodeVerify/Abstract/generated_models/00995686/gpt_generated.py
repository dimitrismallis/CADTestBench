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
        outer_radius = 20
        inner_radius = 15
        height = 40
        sector_angle = 90  # degrees
    
        # Helper to get (x, y) from polar coordinates
        def polar(r, angle_deg):
            angle_rad = math.radians(angle_deg)
            return (r * math.cos(angle_rad), r * math.sin(angle_rad))
    
        # Create the sector profile for the cut
        sector = (
            cq.Workplane("XY")
            .moveTo(*polar(outer_radius, 0))
            .radiusArc(polar(outer_radius, sector_angle), outer_radius)
            .lineTo(*polar(inner_radius, sector_angle))
            .radiusArc(polar(inner_radius, 0), -inner_radius)
            .close()
        )
    
        # Create the full hollow cylinder
        pipe = (
            cq.Workplane("XY")
            .circle(outer_radius)
            .circle(inner_radius)
            .extrude(height)
        )
    
        # Create the sector to cut away
        sector_cut = sector.extrude(height)
    
        # Subtract the sector from the pipe
        result = pipe.cut(sector_cut)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00995686/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00995686/gpt_generated.step')
