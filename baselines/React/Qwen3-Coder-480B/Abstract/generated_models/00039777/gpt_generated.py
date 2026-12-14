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
        # Create a sketch for the modified pentagon
        s = cq.Sketch()
    
        # Define parameters
        radius = 10  # Radius of circumscribed circle
        angle_offset = 90  # Rotate so one vertex is at the top
        break_ratio = 0.9  # Position of break points along edges (closer to 1 = closer to 180°)
    
        # Calculate vertices of a regular pentagon
        vertices = []
        for i in range(5):
            angle = math.radians(angle_offset + i * 72)  # 72 degrees between vertices
            x = radius * math.cos(angle)
            y = radius * math.sin(angle)
            vertices.append((x, y))
    
        # Extract vertices
        v0 = vertices[0]  # Top vertex
        v1 = vertices[1]  # Upper right
        v2 = vertices[2]  # Lower right
        v3 = vertices[3]  # Lower left
        v4 = vertices[4]  # Upper left
    
        # Calculate break points on the top two edges
        # Break point on edge v0-v1
        bp1 = (v0[0] + (v1[0] - v0[0]) * (1 - break_ratio), 
               v0[1] + (v1[1] - v0[1]) * (1 - break_ratio))
    
        # Break point on edge v1-v2
        bp2 = (v1[0] + (v2[0] - v1[0]) * break_ratio, 
               v1[1] + (v2[1] - v1[1]) * break_ratio)
    
        # Draw the modified pentagon using segments
        s = s.segment(v0, bp1, tag="s1") \
             .segment(bp1, v1, tag="s2") \
             .segment(v1, bp2, tag="s3") \
             .segment(bp2, v2, tag="s4") \
             .segment(v2, v3, tag="s5") \
             .segment(v3, v4, tag="s6") \
             .segment(v4, v0, tag="s7") \
             .assemble()
    
        # Extrude the sketch
        result = cq.Workplane("XY").placeSketch(s).extrude(5)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00039777/gpt_generated.stl')
