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
        base = 40.0       # base of the right-angled triangle
        height = 90.0     # height > 2x base
        thickness = 5.0   # wall thickness of the rack
        extrude_depth = 8.0  # depth of extrusion
    
        # Right-angled triangle vertices (right angle at origin bottom-left)
        # A = (0, 0)  - right angle corner
        # B = (base, 0) - bottom right
        # C = (0, height) - top left
    
        # Outer triangle vertices
        A = (0.0, 0.0)
        B = (base, 0.0)
        C = (0.0, height)
    
        # Compute inner triangle vertices by offsetting inward
        # For a right-angled triangle, we offset each edge inward by 'thickness'
        # 
        # The three edges:
        # AB: along x-axis (y=0), inward normal is +Y
        # AC: along y-axis (x=0), inward normal is +X
        # BC: hypotenuse from (base,0) to (0,height)
        #
        # For the inner triangle, we move each vertex inward along the angle bisector
        # 
        # At right angle vertex A (0,0): bisector direction is (1,1)/sqrt(2)
        # offset distance along bisector = thickness / sin(45°) = thickness * sqrt(2)
        # A_inner = (thickness, thickness)
        #
        # At vertex B (base, 0): angle between AB (going left, -x) and BC (going to C)
        # BC direction from B: (0-base, height-0) = (-base, height), normalized
        # AB direction from B: (-1, 0)
        # Angle at B: angle between (-1,0) and (-base, height)/|BC|
        # 
        # At vertex C (0, height): angle between CA (going down, -y) and CB
        # 
        # Let's use a simpler approach: compute inner offsets using the inset formula
    
        # Hypotenuse length
        hyp = math.sqrt(base**2 + height**2)
    
        # Unit vectors along each edge (outward normals for inward offset)
        # Edge AB: from A to B = (1, 0), inward normal = (0, 1)
        # Edge BC: from B to C = (-base/hyp, height/hyp), inward normal = (height/hyp, base/hyp)
        # Edge CA: from C to A = (0, -1), inward normal = (1, 0)  -- wait, from C to A = (0,-1), inward normal = (1, 0)
    
        # For each vertex, the inner offset = thickness / sin(half_angle) along bisector
        # But easier: use the formula for polygon inset
    
        # Vertex A (right angle = 90°):
        # Bisector of angle at A between edges AB (+x) and AC (+y) → direction (1,1)/sqrt(2)
        # Inset distance along bisector = thickness / sin(45°) = thickness * sqrt(2)
        angle_A = math.pi / 2  # 90 degrees
        bisect_A = (math.cos(math.pi/4), math.sin(math.pi/4))  # (1,1)/sqrt(2)
        d_A = thickness / math.sin(angle_A / 2)
        A_in = (A[0] + bisect_A[0] * d_A, A[1] + bisect_A[1] * d_A)
    
        # Vertex B (base, 0):
        # Edges meeting at B: BA direction = (-1, 0), BC direction = (-base/hyp, height/hyp)
        # Angle at B:
        cos_B = (-1) * (-base/hyp) + 0 * (height/hyp)  # dot product of unit vectors
        angle_B = math.acos(cos_B)
        # Bisector direction: normalize sum of unit vectors of the two edges from B
        ba_unit = (-1.0, 0.0)
        bc_unit = (-base/hyp, height/hyp)
        bisect_B_raw = (ba_unit[0] + bc_unit[0], ba_unit[1] + bc_unit[1])
        bisect_B_len = math.sqrt(bisect_B_raw[0]**2 + bisect_B_raw[1]**2)
        bisect_B = (bisect_B_raw[0]/bisect_B_len, bisect_B_raw[1]/bisect_B_len)
        d_B = thickness / math.sin(angle_B / 2)
        B_in = (B[0] + bisect_B[0] * d_B, B[1] + bisect_B[1] * d_B)
    
        # Vertex C (0, height):
        # Edges meeting at C: CB direction = (base/hyp, -height/hyp), CA direction = (0, -1)
        cb_unit = (base/hyp, -height/hyp)
        ca_unit = (0.0, -1.0)
        cos_C = cb_unit[0]*ca_unit[0] + cb_unit[1]*ca_unit[1]
        angle_C = math.acos(cos_C)
        bisect_C_raw = (cb_unit[0] + ca_unit[0], cb_unit[1] + ca_unit[1])
        bisect_C_len = math.sqrt(bisect_C_raw[0]**2 + bisect_C_raw[1]**2)
        bisect_C = (bisect_C_raw[0]/bisect_C_len, bisect_C_raw[1]/bisect_C_len)
        d_C = thickness / math.sin(angle_C / 2)
        C_in = (C[0] + bisect_C[0] * d_C, C[1] + bisect_C[1] * d_C)
    
        print(f"Outer: A={A}, B={B}, C={C}")
        print(f"Inner: A_in={A_in}, B_in={B_in}, C_in={C_in}")
    
        # Create the hollow triangle using Sketch API
        # Outer triangle (additive) and inner triangle (subtractive)
        s = (
            cq.Sketch()
            # Outer triangle
            .polygon([A, B, C], mode="a")
            # Inner triangle (subtract)
            .polygon([A_in, B_in, C_in], mode="s")
        )
    
        result = cq.Workplane("XY").placeSketch(s).extrude(extrude_depth)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00980412/gpt_generated.stl')
