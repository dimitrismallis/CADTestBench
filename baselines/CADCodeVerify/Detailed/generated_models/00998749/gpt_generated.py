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
        # Parameters from prompt
        base_width = 0.440093
        base_height = 0.143395
        base_depth = 0.143395
    
        # Wall thickness should be thinner than the base thickness
        wall_thickness = min(base_width, base_height) * 0.18  # much thinner than base
    
        wall_outer_width = base_width
        wall_outer_height = base_height
        # Use prompt's inner wall dimensions
        wall_inner_width = 0.382387
        wall_inner_height = 0.721321
        wall_height = 0.131228
        fillet_radius = 0.017381
    
        # Create the base
        base = (
            cq.Workplane("XY")
            .rect(base_width, base_height)
            .extrude(base_depth)
        )
    
        # On top face, sketch two rectangles for the wall (outer and inner)
        wall_profile = (
            cq.Workplane("XY")
            .workplane(offset=base_depth)
            .rect(wall_outer_width, wall_outer_height)
            .rect(wall_inner_width, wall_inner_height)
            .extrude(wall_height)
        )
    
        # Union base and wall
        box_with_walls = base.union(wall_profile)
    
        # Fillet the inside vertical edges of the wall
        x_inner = wall_inner_width / 2
        y_inner = wall_inner_height / 2
    
        # Reduce fillet radius if it's too large for the wall thickness
        max_fillet = min(
            (wall_outer_width - wall_inner_width)/2,
            (wall_outer_height - wall_inner_height)/2
        ) * 0.9
        safe_fillet_radius = min(fillet_radius, max_fillet)
    
        # Select vertical edges at the inner rectangle corners
        def is_inner_vertical_edge(edge):
            p1 = edge.startPoint()
            p2 = edge.endPoint()
            # Check if edge is vertical (x and y are the same)
            if (abs(p1.x - p2.x) > 1e-6) or (abs(p1.y - p2.y) > 1e-6):
                return False
            # Check if x and y are at the inner rectangle corners (within tolerance)
            x_ok = abs(abs(p1.x) - x_inner) < 1e-4
            y_ok = abs(abs(p1.y) - y_inner) < 1e-4
            # Check if z is within the wall height
            z_min = base_depth - 1e-4
            z_max = base_depth + wall_height + 1e-4
            z1_ok = z_min <= p1.z <= z_max
            z2_ok = z_min <= p2.z <= z_max
            return x_ok and y_ok and z1_ok and z2_ok
    
        if safe_fillet_radius > 0:
            box_with_walls = box_with_walls.edges().filter(is_inner_vertical_edge).fillet(safe_fillet_radius)
    
        # Also fillet the inside bottom horizontal edges of the wall (where wall meets base)
        def is_inner_bottom_edge(edge):
            p1 = edge.startPoint()
            p2 = edge.endPoint()
            # Check if edge is horizontal (z is the same)
            if abs(p1.z - p2.z) > 1e-6:
                return False
            # Check if z is at the base top
            z_ok = abs(p1.z - base_depth) < 1e-4 and abs(p2.z - base_depth) < 1e-4
            # Check if x and y are at the inner rectangle corners (within tolerance)
            x1_ok = abs(abs(p1.x) - x_inner) < 1e-4 or abs(abs(p2.x) - x_inner) < 1e-4
            y1_ok = abs(abs(p1.y) - y_inner) < 1e-4 or abs(abs(p2.y) - y_inner) < 1e-4
            return z_ok and (x1_ok or y1_ok)
    
        if safe_fillet_radius > 0:
            box_with_walls = box_with_walls.edges().filter(is_inner_bottom_edge).fillet(safe_fillet_radius)
    
        # Final translation
        final_x = (base_width / 2) - 0.030417
        final_y = (base_height / 2) - 0.030417 + 0.001564
        final_z = (base_depth + wall_height) / 2
    
        result = box_with_walls.translate((final_x, final_y, final_z))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00998749/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00998749/gpt_generated.step')
