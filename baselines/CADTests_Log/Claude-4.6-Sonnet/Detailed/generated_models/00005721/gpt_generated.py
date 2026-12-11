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
        length = 1.5       # X bounding box extent
        width  = 0.73113   # Y bounding box extent
        depth  = 0.00472   # extrusion depth
    
        # --- Step 1: Define triangle vertices ---
        # Obtuse scalene triangle:
        #   - Bounding box xlen = 1.5, ylen = 0.73113
        #   - Centroid at origin (centered)
        #   - One vertex pointing up (+Y), two at bottom
        #   - One angle > 90° (obtuse), all sides different (scalene)
        #
        # Layout:
        #   v1 = (x1, -h1)  bottom-left  (leftmost point)
        #   v2 = (x2, -h1)  bottom-middle
        #   v3 = (x3,  h2)  top-right vertex (pointing up, rightmost)
        #
        # Constraints:
        #   h1 + h2 = width,  centroid_y=0 => h2=2*h1 => h1=width/3
        #   centroid_x = (x1+x2+x3)/3 = 0 => x1+x2+x3 = 0
        #   bounding box xlen = x3 - x1 = 1.5  (x3 is rightmost, x1 is leftmost)
        #   x1 < x2 < x3  (x2 between the other two)
        #
        # Choose x1=-0.9, x3=0.6 => x3-x1=1.5 ✓
        #        x2 = -(x1+x3) = 0.3  (between -0.9 and 0.6 ✓)
        #
        # Obtuse at v2: vectors v2->v1=(-1.2,0), v2->v3=(0.3, h1+h2)
        #   dot = -1.2*0.3 = -0.36 < 0 => obtuse at v2 ✓
    
        h1 = width / 3.0          # 0.24371
        h2 = 2.0 * width / 3.0   # 0.48742
    
        x1 = -0.9
        x3 =  0.6   # x3 - x1 = 1.5 ✓ (x3 is rightmost)
        x2 = -(x1 + x3)  # = 0.3  (centroid_x = 0)
    
        v1 = (x1, -h1)   # bottom-left
        v2 = (x2, -h1)   # bottom-middle
        v3 = (x3,  h2)   # top-right (pointing up)
    
        print(f"[Step 1 - Vertices] v1={v1}, v2={v2}, v3={v3}")
        print(f"[Step 1 - Vertices] BBox xlen = x3-x1 = {x3-x1:.5f} (expected {length})")
        print(f"[Step 1 - Vertices] BBox ylen = h1+h2 = {h1+h2:.5f} (expected {width})")
        print(f"[Step 1 - Vertices] Centroid X = {(x1+x2+x3)/3:.5f} (expected 0)")
        print(f"[Step 1 - Vertices] Centroid Y = {(-h1-h1+h2)/3:.5f} (expected 0)")
    
        # Compute bounding box of triangle
        xs = [x1, x2, x3]
        ys = [-h1, -h1, h2]
        bbox_xlen = max(xs) - min(xs)
        bbox_ylen = max(ys) - min(ys)
        print(f"[Step 1 - BBox] Triangle bbox xlen={bbox_xlen:.5f} (expected {length})")
        print(f"[Step 1 - BBox] Triangle bbox ylen={bbox_ylen:.5f} (expected {width})")
        print(f"[Step 1 - BBox] {'PASS' if abs(bbox_xlen-length)<0.001 and abs(bbox_ylen-width)<0.001 else 'MISMATCH'}")
    
        # Compute actual triangle area via cross product
        # area = 0.5 * |( v2-v1 ) x ( v3-v1 )|
        e1 = (x2 - x1, -h1 - (-h1))   # = (x2-x1, 0)
        e2 = (x3 - x1, h2  - (-h1))   # = (x3-x1, h1+h2)
        cross_z = e1[0]*e2[1] - e1[1]*e2[0]
        tri_area = 0.5 * abs(cross_z)
        expected_vol = tri_area * depth
        print(f"[Step 1 - Area] Triangle area (cross product) = {tri_area:.8f}")
        print(f"[Step 1 - Area] Expected volume = {expected_vol:.8f}")
    
        # Compute angles
        def angle_at(A, B, C):
            """Angle at vertex A, between sides AB and AC."""
            AB = (B[0]-A[0], B[1]-A[1])
            AC = (C[0]-A[0], C[1]-A[1])
            dot = AB[0]*AC[0] + AB[1]*AC[1]
            mag_AB = math.sqrt(AB[0]**2 + AB[1]**2)
            mag_AC = math.sqrt(AC[0]**2 + AC[1]**2)
            cos_a = dot / (mag_AB * mag_AC)
            cos_a = max(-1.0, min(1.0, cos_a))
            return math.degrees(math.acos(cos_a))
    
        ang1 = angle_at(v1, v2, v3)
        ang2 = angle_at(v2, v1, v3)
        ang3 = angle_at(v3, v1, v2)
        print(f"[Step 1 - Angles] At v1={ang1:.2f}°, at v2={ang2:.2f}°, at v3={ang3:.2f}°, sum={ang1+ang2+ang3:.2f}°")
        is_obtuse  = any(a > 90 for a in [ang1, ang2, ang3])
        is_scalene = (abs(ang1-ang2) > 0.01 and abs(ang2-ang3) > 0.01 and abs(ang1-ang3) > 0.01)
        print(f"[Step 1 - Type] Obtuse={is_obtuse}, Scalene={is_scalene}")
        print(f"[Step 1 - Type] {'PASS' if is_obtuse and is_scalene else 'MISMATCH: not obtuse scalene'}")
    
        # --- Step 2: Build 2D wire and extrude ---
        result = (
            cq.Workplane("XY")
            .moveTo(v1[0], v1[1])
            .lineTo(v2[0], v2[1])
            .lineTo(v3[0], v3[1])
            .close()
            .extrude(depth)
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"\n[Step 2 - Extrude] BoundingBox: xlen={bb.xlen:.5f}, ylen={bb.ylen:.5f}, zlen={bb.zlen:.5f}")
        print(f"[Step 2 - Extrude] Expected:    xlen={length:.5f}, ylen={width:.5f}, zlen={depth:.5f}")
        print(f"[Step 2 - Extrude] xlen {'PASS' if abs(bb.xlen - length) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] ylen {'PASS' if abs(bb.ylen - width)  < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] zlen {'PASS' if abs(bb.zlen - depth)  < 0.001 else 'MISMATCH'}")
    
        vol = result.val().Volume()
        print(f"[Step 2 - Extrude] Volume: {vol:.8f} (expected ≈{expected_vol:.8f})")
        print(f"[Step 2 - Extrude] Volume {'PASS' if abs(vol - expected_vol) / expected_vol < 0.02 else 'MISMATCH'}")
    
        face_count = result.faces().size()
        print(f"[Step 2 - Extrude] Face count: {face_count} (expected 5 for triangular prism)")
        print(f"[Step 2 - Extrude] Faces {'PASS' if face_count == 5 else 'MISMATCH'}")
    
        # --- Step 3: Verify center of mass ---
        com = cq.Shape.centerOfMass(result.val())
        print(f"\n[Step 3 - CoM] CoM = ({com.x:.5f}, {com.y:.5f}, {com.z:.5f})")
        print(f"[Step 3 - CoM] Expected ≈ (0, 0, {depth/2:.5f})")
        print(f"[Step 3 - CoM] X {'PASS' if abs(com.x) < 0.01 else 'MISMATCH'}")
        print(f"[Step 3 - CoM] Y {'PASS' if abs(com.y) < 0.01 else 'MISMATCH'}")
        print(f"[Step 3 - CoM] Z {'PASS' if abs(com.z - depth/2) < 0.001 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb = result.val().BoundingBox()
    
        # Bounding box dimensions
        assert abs(bb.xlen - length) < TOL, \
            f"X extent: expected {length}, got {bb.xlen}"
        assert abs(bb.ylen - width) < TOL, \
            f"Y extent: expected {width}, got {bb.ylen}"
        assert abs(bb.zlen - depth) < TOL, \
            f"Z extent: expected {depth}, got {bb.zlen}"
    
        # Z positioning: extruded from z=0 upward
        assert abs(bb.zmin) < TOL, \
            f"Z min should be ~0, got {bb.zmin}"
        assert abs(bb.zmax - depth) < TOL, \
            f"Z max should be ~{depth}, got {bb.zmax}"
    
        # Top vertex pointing up: ymax > 0, ymin < 0
        assert bb.ymax > 0, f"Top vertex should be at positive Y, got ymax={bb.ymax}"
        assert bb.ymin < 0, f"Bottom edge should be at negative Y, got ymin={bb.ymin}"
    
        # Volume: actual triangle area (from cross product) * depth
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.02, \
            f"Volume: expected ~{expected_vol:.8f}, got {actual_vol:.8f}"
    
        # Face count: triangular prism = 5 faces
        assert result.faces().size() == 5, \
            f"Face count: expected 5, got {result.faces().size()}"
    
        # Edge count: triangular prism = 9 edges
        assert result.edges().size() == 9, \
            f"Edge count: expected 9, got {result.edges().size()}"
    
        # Vertex count: triangular prism = 6 vertices
        assert result.vertices().size() == 6, \
            f"Vertex count: expected 6, got {result.vertices().size()}"
    
        # Triangle type: obtuse and scalene
        assert is_obtuse,  "Triangle must be obtuse (one angle > 90°)"
        assert is_scalene, "Triangle must be scalene (all angles different)"
    
        # Center of mass: centroid at (0,0) in XY, midpoint in Z
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < 0.01, \
            f"CoM X should be ~0 (centroid centered), got {com.x}"
        assert abs(com.y) < 0.01, \
            f"CoM Y should be ~0 (centroid centered), got {com.y}"
        assert abs(com.z - depth/2) < TOL, \
            f"CoM Z should be ~{depth/2}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00005721/gpt_generated.stl')
