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
        large_diameter = 50.0
        small_diameter = 20.0
        separation = 50.0  # Distance between centers
    
        # Calculate radii
        large_radius = large_diameter / 2
        small_radius = small_diameter / 2
    
        # Calculate tangent lines between circles
        # For two circles with centers at (0,0) and (d,0) with radii R and r
        # Distance between centers
        d = separation
    
        # For external tangents:
        if d > abs(large_radius - small_radius):  # Check if tangents exist
            # Angle for tangent lines
            sin_alpha = (large_radius - small_radius) / d
            alpha = math.asin(sin_alpha)
    
            # Points on large circle
            x1_large = large_radius * math.sin(alpha)
            y1_large = large_radius * math.cos(alpha)
            x2_large = -large_radius * math.sin(alpha)
            y2_large = large_radius * math.cos(alpha)
    
            # Points on small circle (shifted by separation)
            x1_small = separation - small_radius * math.sin(alpha)
            y1_small = small_radius * math.cos(alpha)
            x2_small = separation + small_radius * math.sin(alpha)
            y2_small = small_radius * math.cos(alpha)
    
            # Create a sketch with a closed path
            s = cq.Sketch()
    
            # Start from the first tangent point on large circle
            # Go around the large circle (major portion)
            # Then to small circle via first tangent
            # Around small circle
            # Back to large circle via second tangent
            # And close
    
            # We'll approximate the path with lines for simplicity
            # In reality, a chain would follow the circular paths more closely
    
            # Let's create a trapezoidal approximation of the chain path
            # Points of the trapezoid
            points = [
                (x1_large, y1_large),
                (x1_small, y1_small),
                (x2_small, y2_small),
                (x2_large, y2_large)
            ]
    
            # Create closed polygon from these points
            s = s.polygon(points)
    
        # Extrude the sketch
        result = cq.Workplane("XY").placeSketch(s).extrude(5)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00037276/gpt_generated.stl')
