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
        # Generate heart shape points using parametric equations
        # x = 16 * sin^3(t)
        # y = 13*cos(t) - 5*cos(2t) - 2*cos(3t) - cos(4t)
    
        num_points = 100
        scale = 1.0  # scale factor in mm
    
        points = []
        for i in range(num_points):
            t = 2 * math.pi * i / num_points
            x = 16 * math.sin(t) ** 3
            y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
            points.append((x * scale, y * scale))
    
        # Close the spline by adding the first point at the end
        points.append(points[0])
    
        # Create the heart shape using a spline and extrude it
        extrude_height = 10  # mm
    
        result = (
            cq.Workplane("XY")
            .spline(points, periodic=False, includeCurrent=False)
            .close()
            .extrude(extrude_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00857821/gpt_generated.stl')
