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
        R = 20  # "radius" of pentagon (distance from center to vertex)
        extrusion_height = 8
        epsilon = math.radians(3)  # small angle to break the top edges
    
        # Regular pentagon points (for reference)
        # We'll modify the top two vertices to split each into two points
        angles = [math.radians(a) for a in [270, 342, 54, 126, 198]]  # start at bottom, CCW
    
        # Compute base pentagon points
        base_pts = [(R * math.cos(a), R * math.sin(a)) for a in angles]
    
        # We'll split the top two edges (between pts 1-2 and 2-3) into two each
        # Find points 1, 2, 3
        p1 = np.array(base_pts[1])
        p2 = np.array(base_pts[2])
        p3 = np.array(base_pts[3])
    
        # For edge p1-p2, insert a point very close to p2 along the edge
        split1 = p1 + (p2 - p1) * 0.48  # almost at p2
        split2 = p1 + (p2 - p1) * 0.96  # even closer to p2
    
        # For edge p2-p3, insert a point very close to p2 along the edge
        split3 = p2 + (p3 - p2) * 0.04  # just after p2
        split4 = p2 + (p3 - p2) * 0.52  # almost at p3
    
        # Construct the 7-point polygon:
        # Start at base_pts[0] (bottom), then base_pts[1], split1, split2, split3, split4, base_pts[4]
        pts = [
            base_pts[0],         # bottom
            base_pts[1],         # lower right
            tuple(split1),       # first split on top-right edge
            tuple(split2),       # second split on top-right edge (almost at p2)
            tuple(split3),       # first split on top-left edge (just after p2)
            tuple(split4),       # second split on top-left edge (almost at p3)
            base_pts[4],         # lower left
        ]
    
        # Close the polygon by returning to the first point
        pts.append(base_pts[0])
    
        # Build the profile and extrude
        result = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(extrusion_height)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00039777/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00039777/gpt_generated.step')
