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
        # Triangle dimensions
        length = 1.5
        width = 0.73113
        depth = 0.00472
    
        # Define vertices of an obtuse scalene triangle
        # V1 at origin, V2 along x-axis, V3 offset to create obtuse scalene shape
        # with apex pointing upward
        v1 = (0.0, 0.0)
        v2 = (length, 0.0)
        v3 = (0.3, width)  # offset x to make it scalene and obtuse
    
        # Compute centroid to center the triangle at origin
        cx = (v1[0] + v2[0] + v3[0]) / 3.0
        cy = (v1[1] + v2[1] + v3[1]) / 3.0
    
        # Shift vertices so centroid is at origin
        p1 = (v1[0] - cx, v1[1] - cy)
        p2 = (v2[0] - cx, v2[1] - cy)
        p3 = (v3[0] - cx, v3[1] - cy)
    
        # Verify it's obtuse and scalene
        # Side lengths
        def dist(a, b):
            return math.sqrt((b[0]-a[0])**2 + (b[1]-a[1])**2)
    
        s1 = dist(p1, p2)
        s2 = dist(p2, p3)
        s3 = dist(p3, p1)
    
        print(f"Side lengths: {s1:.4f}, {s2:.4f}, {s3:.4f}")
    
        # Check obtuse: largest side squared > sum of other two squared
        sides = sorted([s1, s2, s3])
        is_obtuse = sides[2]**2 > sides[0]**2 + sides[1]**2
        print(f"Is obtuse: {is_obtuse}")
        print(f"Centroid shift: ({cx:.4f}, {cy:.4f})")
        print(f"Vertices: {p1}, {p2}, {p3}")
    
        # Create the triangle using CadQuery
        # Build the profile as a closed wire using lineTo
        result = (
            cq.Workplane("XY")
            .moveTo(p1[0], p1[1])
            .lineTo(p2[0], p2[1])
            .lineTo(p3[0], p3[1])
            .close()
            .extrude(depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00005721/gpt_generated.stl')
