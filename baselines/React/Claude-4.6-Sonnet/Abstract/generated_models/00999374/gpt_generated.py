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
        # ── 1. Irregular rhombus (bucket/scoop) ──────────────────────────────────
        # Define 4 vertices of an irregular rhombus (quadrilateral)
        # Points in XY plane, making an irregular rhombus shape
        p0 = (0,   0)
        p1 = (60,  10)
        p2 = (70,  50)
        p3 = (10,  45)
    
        bucket = (
            cq.Workplane("XY")
            .moveTo(*p0)
            .lineTo(*p1)
            .lineTo(*p2)
            .lineTo(*p3)
            .close()
            .extrude(15)   # 15 mm depth
        )
    
        # ── 2. Find the center of the top edge (p2→p3) to attach the arm ─────────
        # Edge from p2=(70,50) to p3=(10,45)
        # Midpoint of that edge:
        mid_x = (p2[0] + p3[0]) / 2.0   # = 40
        mid_y = (p2[1] + p3[1]) / 2.0   # = 47.5
    
        # Direction vector of the edge p2→p3
        dx = p3[0] - p2[0]   # -60
        dy = p3[1] - p2[1]   # -5
        length = math.sqrt(dx*dx + dy*dy)
        # Outward normal (perpendicular, pointing away from interior)
        # Rotate edge direction 90° CCW: (-dy, dx)
        nx = -dy / length
        ny =  dx / length
    
        # ── 3. Rectangular prism arm ──────────────────────────────────────────────
        arm_length = 80   # how far the arm extends
        arm_width  = 12   # width of arm cross-section
        arm_height = 15   # same as bucket extrusion depth
    
        # The arm extends outward from the midpoint of the top edge.
        # We'll build it on the XY plane and then position it.
        # Arm runs along the outward normal direction from mid_x, mid_y.
    
        # Angle of the outward normal in XY plane
        angle_deg = math.degrees(math.atan2(ny, nx))
    
        # Build arm as a box, then rotate and translate into position
        # The arm box: length along X, width along Y, height along Z
        # After creation, rotate by angle_deg about Z, then translate to midpoint
        arm = (
            cq.Workplane("XY")
            .box(arm_length, arm_width, arm_height, centered=(False, True, False))
            .rotate((0, 0, 0), (0, 0, 1), angle_deg)
            .translate((mid_x, mid_y, 0))
        )
    
        # ── 4. Combine bucket + arm ───────────────────────────────────────────────
        result = bucket.union(arm)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00999374/gpt_generated.stl')
