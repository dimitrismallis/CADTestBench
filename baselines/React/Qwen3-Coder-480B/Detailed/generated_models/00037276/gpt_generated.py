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
        # Define parameters
        large_diameter = 0.485133
        small_diameter = 0.157385
        extrude_width = 0.243343
    
        large_radius = large_diameter / 2
        small_radius = small_diameter / 2
    
        # Calculate separation distance
        total_length = 0.993343
        separation = total_length - (large_radius + small_radius)
    
        # Calculate tangent points
        d = separation
        r1 = large_radius
        r2 = small_radius
    
        # For external tangents
        if d > abs(r1 - r2):  # Check if external tangents exist
            sin_alpha = (r1 - r2) / d
            cos_alpha = math.sqrt(1 - sin_alpha**2)
    
            # Points on large circle (top tangent)
            x1_t1 = r1 * cos_alpha
            y1_t1 = r1 * sin_alpha
            # Points on large circle (bottom tangent)
            x1_t2 = r1 * cos_alpha
            y1_t2 = -r1 * sin_alpha
    
            # Points on small circle (top tangent)
            x2_t1 = separation - r2 * cos_alpha
            y2_t1 = r2 * sin_alpha
            # Points on small circle (bottom tangent)
            x2_t2 = separation - r2 * cos_alpha
            y2_t2 = -r2 * sin_alpha
    
            # Create the chain shape
            chain_shape = (
                cq.Workplane("XY")
                .moveTo(x1_t1, y1_t1)  # Start at top tangent point of large circle
                .lineTo(x2_t1, y2_t1)  # Line to top tangent point of small circle
                .radiusArc((x2_t2, y2_t2), -small_radius)  # Bottom of small circle
                .lineTo(x1_t2, y1_t2)  # Line to bottom tangent point of large circle
                .radiusArc((x1_t1, y1_t1), -large_radius)  # Bottom of large circle back to start
                .close()
            )
    
            # Extrude the shape
            result = chain_shape.extrude(extrude_width)
        else:
            # Fallback case - create a simple rectangle
            width = large_diameter + separation + small_diameter
            height = max(large_diameter, small_diameter)
            result = cq.Workplane("XY").box(width, height, extrude_width)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00037276/gpt_generated.stl')
