import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Triangle vertices (obtuse scalene) ---
        # A=(0,0), B=(10,0), C=(9,2)
        # Side AB = 10
        # Side BC = sqrt((10-9)^2 + (0-2)^2) = sqrt(1+4) = sqrt(5) ≈ 2.236
        # Side AC = sqrt((0-9)^2 + (0-2)^2) = sqrt(81+4) = sqrt(85) ≈ 9.220
        # All sides different → SCALENE ✓
        # Angle at C: cos(C) = (BC^2 + AC^2 - AB^2) / (2*BC*AC)
        #           = (5 + 85 - 100) / (2 * sqrt(5) * sqrt(85))
        #           = -10 / (2 * sqrt(425))
        #           = -10 / 41.23 ≈ -0.2425 → angle ≈ 104° → OBTUSE ✓
    
        Ax, Ay = 0.0, 0.0
        Bx, By = 10.0, 0.0
        Cx, Cy = 9.0, 2.0
        thickness = 2.0
    
        # Compute side lengths
        AB = math.sqrt((Bx - Ax)**2 + (By - Ay)**2)
        BC = math.sqrt((Cx - Bx)**2 + (Cy - By)**2)
        AC = math.sqrt((Cx - Ax)**2 + (Cy - Ay)**2)
    
        print(f"[Triangle Properties]")
        print(f"  Side AB = {AB:.4f}")
        print(f"  Side BC = {BC:.4f}")
        print(f"  Side AC = {AC:.4f}")
        print(f"  Scalene (all sides different): {abs(AB-BC)>0.01 and abs(BC-AC)>0.01 and abs(AB-AC)>0.01}")
    
        # Compute angles using law of cosines
        cos_A = (AB**2 + AC**2 - BC**2) / (2 * AB * AC)
        cos_B = (AB**2 + BC**2 - AC**2) / (2 * AB * BC)
        cos_C = (BC**2 + AC**2 - AB**2) / (2 * BC * AC)
    
        angle_A = math.degrees(math.acos(max(-1, min(1, cos_A))))
        angle_B = math.degrees(math.acos(max(-1, min(1, cos_B))))
        angle_C = math.degrees(math.acos(max(-1, min(1, cos_C))))
    
        print(f"  Angle at A = {angle_A:.2f}°")
        print(f"  Angle at B = {angle_B:.2f}°")
        print(f"  Angle at C = {angle_C:.2f}°")
        print(f"  Sum of angles = {angle_A + angle_B + angle_C:.2f}° (expected 180°)")
        print(f"  Obtuse (one angle > 90°): {max(angle_A, angle_B, angle_C) > 90.0}")
    
        # --- Step 1: Create the 2D triangle profile using lineTo/close ---
        triangle_profile = (
            cq.Workplane("XY")
            .moveTo(Ax, Ay)
            .lineTo(Bx, By)
            .lineTo(Cx, Cy)
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire_count = triangle_profile.wires().size()
        print(f"\n[Step 1 - Triangle Profile]")
        print(f"  Wire count: {wire_count} (expected: 1)")
        print(f"  {'PASS' if wire_count == 1 else 'MISMATCH: wire count wrong'}")
    
        # --- Step 2: Extrude the triangle to create a 3D solid ---
        result = triangle_profile.extrude(thickness)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        # Expected bounding box:
        # x: 0 to 10 → xlen = 10
        # y: 0 to 2  → ylen = 2
        # z: 0 to 2  → zlen = 2 (thickness)
        expected_xlen = 10.0
        expected_ylen = 2.0
        expected_zlen = thickness
    
        # Expected volume = area of triangle * thickness
        # Area = 0.5 * |AB x AC| = 0.5 * |(Bx-Ax)*(Cy-Ay) - (Cx-Ax)*(By-Ay)|
        #      = 0.5 * |10*2 - 9*0| = 0.5 * 20 = 10.0
        tri_area = 0.5 * abs((Bx - Ax) * (Cy - Ay) - (Cx - Ax) * (By - Ay))
        expected_vol = tri_area * thickness
    
        print(f"\n[Step 2 - Extruded Triangle]")
        print(f"  BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"  Expected:    x={expected_xlen:.4f}, y={expected_ylen:.4f}, z={expected_zlen:.4f}")
        print(f"  Volume: {vol:.4f} (expected: {expected_vol:.4f})")
        print(f"  Triangle area: {tri_area:.4f}")
    
        face_count = result.faces().size()
        edge_count = result.edges().size()
        vertex_count = result.vertices().size()
        print(f"  Faces: {face_count} (expected: 5 — 2 triangular + 3 rectangular)")
        print(f"  Edges: {edge_count} (expected: 9 — 3 per triangular face + 3 vertical)")
        print(f"  Vertices: {vertex_count} (expected: 6)")
    
        bb_x_ok = abs(bb.xlen - expected_xlen) < 0.01
        bb_y_ok = abs(bb.ylen - expected_ylen) < 0.01
        bb_z_ok = abs(bb.zlen - expected_zlen) < 0.01
        vol_ok = abs(vol - expected_vol) / expected_vol < 0.01
        print(f"  BBox X: {'PASS' if bb_x_ok else 'MISMATCH'}")
        print(f"  BBox Y: {'PASS' if bb_y_ok else 'MISMATCH'}")
        print(f"  BBox Z: {'PASS' if bb_z_ok else 'MISMATCH'}")
        print(f"  Volume: {'PASS' if vol_ok else 'MISMATCH'}")
        print(f"  Faces:  {'PASS' if face_count == 5 else 'MISMATCH'}")
        print(f"  Edges:  {'PASS' if edge_count == 9 else 'MISMATCH'}")
        print(f"  Vertices: {'PASS' if vertex_count == 6 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        # Bounding box
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - 10.0) < TOL, f"BBox X: expected 10.0, got {bb.xlen:.4f}"
        assert abs(bb.ylen - 2.0) < TOL, f"BBox Y: expected 2.0, got {bb.ylen:.4f}"
        assert abs(bb.zlen - 2.0) < TOL, f"BBox Z: expected 2.0, got {bb.zlen:.4f}"
    
        # Volume
        vol = result.val().Volume()
        expected_vol = tri_area * thickness  # = 10.0 * 2.0 = 20.0
        assert abs(vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.4f}, got {vol:.4f}"
    
        # Face count: 2 triangular + 3 rectangular = 5
        assert result.faces().size() == 5, \
            f"Face count: expected 5, got {result.faces().size()}"
    
        # Edge count: 3 (bottom triangle) + 3 (top triangle) + 3 (vertical) = 9
        assert result.edges().size() == 9, \
            f"Edge count: expected 9, got {result.edges().size()}"
    
        # Vertex count: 6 (3 bottom + 3 top)
        assert result.vertices().size() == 6, \
            f"Vertex count: expected 6, got {result.vertices().size()}"
    
        # Planar faces only (no curved surfaces)
        assert result.faces("%Plane").size() == 5, \
            f"Planar faces: expected 5, got {result.faces('%Plane').size()}"
    
        # No cylindrical faces
        assert result.faces("%Cylinder").size() == 0, \
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Triangle is scalene: all sides different
        assert abs(AB - BC) > 0.01, f"Scalene check AB≠BC failed: AB={AB:.4f}, BC={BC:.4f}"
        assert abs(BC - AC) > 0.01, f"Scalene check BC≠AC failed: BC={BC:.4f}, AC={AC:.4f}"
        assert abs(AB - AC) > 0.01, f"Scalene check AB≠AC failed: AB={AB:.4f}, AC={AC:.4f}"
    
        # Triangle is obtuse: one angle > 90°
        assert max(angle_A, angle_B, angle_C) > 90.0, \
            f"Obtuse check failed: max angle = {max(angle_A, angle_B, angle_C):.2f}°"
    
        # Solid count
        assert result.solids().size() == 1, \
            f"Solid count: expected 1, got {result.solids().size()}"
    
        print(f"\n[Final Verification] ALL ASSERTIONS PASSED ✓")
        print(f"  Obtuse scalene triangle prism:")
        print(f"  Vertices: A=({Ax},{Ay}), B=({Bx},{By}), C=({Cx},{Cy})")
        print(f"  Sides: AB={AB:.4f}, BC={BC:.4f}, AC={AC:.4f} (all different → scalene)")
        print(f"  Angles: A={angle_A:.2f}°, B={angle_B:.2f}°, C={angle_C:.2f}° (C > 90° → obtuse)")
        print(f"  Thickness: {thickness}mm, Volume: {vol:.4f}mm³")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00005721/gpt_generated.stl')
