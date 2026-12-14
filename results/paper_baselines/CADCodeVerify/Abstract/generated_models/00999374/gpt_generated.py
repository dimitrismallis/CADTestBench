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
        # --- Parameters ---
        # Rhombus (bucket) points (irregular, not a square)
        p0 = (0, 0)
        p1 = (40, 10)
        p2 = (35, 40)
        p3 = (-5, 30)
        rhombus_pts = [p0, p1, p2, p3]
    
        bucket_thickness = 8
    
        # Rectangular prism (handle/arm)
        arm_length = 50
        arm_width = 8
        arm_height = 8
    
        # --- Model ---
        # 1. Create the irregular rhombus and extrude
        bucket = (
            cq.Workplane("XY")
            .polyline(rhombus_pts)
            .close()
            .extrude(bucket_thickness)
        )
    
        # 2. Find the center of the top edge (between p1 and p2)
        edge_center_x = (p1[0] + p2[0]) / 2
        edge_center_y = (p1[1] + p2[1]) / 2
        edge_center = (edge_center_x, edge_center_y)
    
        # 3. Place the arm so it attaches to the center of the top edge, on top of the bucket
        # The arm will be oriented along +Z, starting at the bucket's top face
        arm = (
            cq.Workplane("XY")
            .center(edge_center_x, edge_center_y)
            .workplane(offset=bucket_thickness)
            .box(arm_length, arm_width, arm_height, centered=(False, True, True))
            .translate((0, 0, 0))  # No translation needed, already positioned
        )
    
        # 4. Union the arm and bucket
        result = bucket.union(arm)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00999374/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00999374/gpt_generated.step')
