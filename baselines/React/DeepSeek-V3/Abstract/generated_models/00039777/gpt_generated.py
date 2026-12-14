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
        # Create a pentagon with clearly visible breaks in top edges
        radius = 10
        angles = [math.radians(90 + i * 72) for i in range(5)]
        points = [(radius * math.cos(a), radius * math.sin(a)) for a in angles]
    
        # Identify top two points (highest Y values)
        top_indices = [i for i, p in enumerate(points) if p[1] > 0]  # Points above x-axis
        top_points = [points[i] for i in top_indices]
    
        # Create modified points with visible angle breaks
        final_points = []
        offset = 1.5  # Larger offset for visible breaks
    
        for i in range(len(points)):
            current = points[i]
            next_i = (i + 1) % 5
            next_p = points[next_i]
    
            final_points.append(current)
    
            # Add break points if this is a top edge
            if i in top_indices and next_i in top_indices:
                # Break the top edge into two segments
                mid_x = (current[0] + next_p[0]) / 2
                mid_y = (current[1] + next_p[1]) / 2
                final_points.append((mid_x - offset, mid_y - offset))
                final_points.append((mid_x + offset, mid_y - offset))
    
        # Create the wire and extrude
        result = (
            cq.Workplane("XY")
            .polyline(final_points)
            .close()
            .extrude(10)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00039777/gpt_generated.stl')
