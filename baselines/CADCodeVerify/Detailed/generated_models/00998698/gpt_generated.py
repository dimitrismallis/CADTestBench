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
        rect_x = 0.5
        rect_y = 0.433013
        thickness = 0.125
        hex_diameter = 0.5
        hex_radius = hex_diameter / 2
        leg_length = 0.75
    
        # Calculate triangle cut size for octagon
        min_side = min(rect_x, rect_y)
        a = (min_side - min_side / math.sqrt(2)) / 2
    
        # Rectangle corners
        xmax = rect_x / 2
        xmin = -rect_x / 2
        ymax = rect_y / 2
        ymin = -rect_y / 2
    
        # Octagon points (starting at top right, CCW)
        oct_pts = [
            (xmax - a, ymax),
            (xmin + a, ymax),
            (xmin, ymax - a),
            (xmin, ymin + a),
            (xmin + a, ymin),
            (xmax - a, ymin),
            (xmax, ymin + a),
            (xmax, ymax - a),
        ]
    
        # Create the octagonal surface and extrude
        base = (
            cq.Workplane("XY")
            .polyline(oct_pts)
            .close()
            .extrude(thickness)
        )
    
        # Place hexagonal legs at the centers of the two short ends (along Y axis)
        y_offset = rect_y / 2
        hex_centers = [
            (0,  y_offset, thickness),   # top (above the surface)
            (0, -y_offset, 0),          # bottom (below the surface)
        ]
    
        # Create the two hexagonal legs
        legs = cq.Workplane("XY")
        # Top leg (extrude up from top face)
        legs = legs.union(
            cq.Workplane("XY")
            .center(0, y_offset)
            .workplane(offset=thickness)
            .polygon(6, hex_diameter)
            .extrude(leg_length)
        )
        # Bottom leg (extrude down from bottom face)
        legs = legs.union(
            cq.Workplane("XY")
            .center(0, -y_offset)
            .polygon(6, hex_diameter)
            .extrude(-leg_length)
        )
    
        # Combine base and legs
        result = base.union(legs)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00998698/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00998698/gpt_generated.step')
