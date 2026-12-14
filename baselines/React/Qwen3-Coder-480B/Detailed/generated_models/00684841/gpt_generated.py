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
        # Step 1: Create a minor sector of a circle (radius 0.18) on the XZ plane
        # Let's make a 30-degree sector
        sector_angle = 30  # degrees
        radius = 0.18
    
        # Calculate points for the sector
        start_angle = -sector_angle/2
        end_angle = sector_angle/2
    
        start_point = (radius * math.cos(math.radians(start_angle)), radius * math.sin(math.radians(start_angle)))
        end_point = (radius * math.cos(math.radians(end_angle)), radius * math.sin(math.radians(end_angle)))
    
        # Create the sector profile on XZ plane
        sector_profile = (
            cq.Workplane("XZ")
            .moveTo(0, 0)
            .lineTo(start_point[0], start_point[1])
            .radiusArc(end_point, radius)
            .lineTo(0, 0)
            .close()
        )
    
        # Step 2: Define a rectangular path (0.0075 × 0.750037) centered at (-0.00375, 0) on XY plane
        path_width = 0.0075
        path_height = 0.750037
        path_center_x = -0.00375
        path_center_y = 0
    
        path = (
            cq.Workplane("XY")
            .center(path_center_x, path_center_y)
            .rect(path_width, path_height)
            .wire()
        )
    
        # Step 3: Extrude the sector along this path
        result = sector_profile.sweep(path, isFrenet=True)
    
        # Step 4: Create a second sector with smaller radius (0.17) for cutting
        inner_radius = 0.17
    
        # Calculate points for the inner sector
        inner_start_point = (inner_radius * math.cos(math.radians(start_angle)), inner_radius * math.sin(math.radians(start_angle)))
        inner_end_point = (inner_radius * math.cos(math.radians(end_angle)), inner_radius * math.sin(math.radians(end_angle)))
    
        # Create the inner sector profile
        inner_sector_profile = (
            cq.Workplane("XZ")
            .moveTo(0, 0)
            .lineTo(inner_start_point[0], inner_start_point[1])
            .radiusArc(inner_end_point, inner_radius)
            .lineTo(0, 0)
            .close()
        )
    
        # Step 5: Create inner solid and cut it from the outer solid
        inner_solid = inner_sector_profile.sweep(path, isFrenet=True)
        result = result.cut(inner_solid)
    
        # Step 6: Translate the final object to (0.180047, -0.375015, 0)
        translation_vector = (0.180047, -0.375015, 0)
        result = result.translate(translation_vector)
    
        # Step 7: Rotate it 180 degrees around Z-axis
        result = result.rotate((0, 0, 0), (0, 0, 1), 180)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00684841/gpt_generated.stl')
