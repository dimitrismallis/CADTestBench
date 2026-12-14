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
        outer_radius = 10
        inner_radius = 4
        points = []
    
        # Calculate the vertices for a 5-pointed star with slightly different angles
        for i in range(10):  # 10 points total (5 outer, 5 inner)
            angle_deg = i * 36 + (i % 2) * 5  # Add variation to every other point
            angle_rad = math.radians(angle_deg)
            radius = outer_radius if i % 2 == 0 else inner_radius
            x = radius * math.cos(angle_rad)
            y = radius * math.sin(angle_rad)
            points.append((x, y))
    
        # Create the star using the fluent API
        result = cq.Workplane("XY").polyline(points).close().extrude(5)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00681589/gpt_generated.stl')
