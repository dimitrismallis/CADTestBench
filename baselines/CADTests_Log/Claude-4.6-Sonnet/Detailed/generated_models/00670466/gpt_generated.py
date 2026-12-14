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
        base = 0.150756       # base length of isosceles triangle
        tri_height = 1.5      # height of triangle (base to apex)
        extrusion = 0.188445  # extrusion depth
    
        half_base = base / 2.0  # = 0.075378
    
        # --- Step 1: Sketch the isosceles triangle profile ---
        # Vertices:
        #   Bottom-left:  (-half_base, 0)
        #   Bottom-right: ( half_base, 0)
        #   Apex:         (0, tri_height)
        # We draw this on the XY plane, then extrude in Z.
    
        result = (
            cq.Workplane("XY")
            .moveTo(-half_base, 0)
            .lineTo(half_base, 0)
            .lineTo(0, tri_height)
            .close()
            .extrude(extrusion)
        )
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        print(f"[Step 1 - Triangle extrude] BoundingBox:")
        print(f"  xlen={bb.xlen:.6f} (expected ~{base:.6f})")
        print(f"  ylen={bb.ylen:.6f} (expected ~{tri_height:.6f})")
        print(f"  zlen={bb.zlen:.6f} (expected ~{extrusion:.6f})")
        print(f"  xmin={bb.xmin:.6f}, xmax={bb.xmax:.6f}")
        print(f"  ymin={bb.ymin:.6f}, ymax={bb.ymax:.6f}")
        print(f"  zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f}")
    
        expected_vol = 0.5 * base * tri_height * extrusion
        actual_vol = result.val().Volume()
        print(f"[Step 1 - Triangle extrude] Volume: {actual_vol:.8f} (expected ~{expected_vol:.8f})")
    
        face_count = result.faces().size()
        print(f"[Step 1 - Triangle extrude] Face count: {face_count} (expected 5 for triangular prism)")
    
        edge_count = result.edges().size()
        print(f"[Step 1 - Triangle extrude] Edge count: {edge_count} (expected 9 for triangular prism)")
    
        vertex_count = result.vertices().size()
        print(f"[Step 1 - Triangle extrude] Vertex count: {vertex_count} (expected 6 for triangular prism)")
    
        # Check base angles (close to 90 degrees)
        # base angle = arctan(tri_height / half_base)
        base_angle_deg = math.degrees(math.atan(tri_height / half_base))
        print(f"[Step 1 - Triangle extrude] Base angle: {base_angle_deg:.4f}° (expected close to 90°)")
    
        # PASS/MISMATCH checks
        tol = 0.001
        x_ok = abs(bb.xlen - base) < tol
        y_ok = abs(bb.ylen - tri_height) < tol
        z_ok = abs(bb.zlen - extrusion) < tol
        vol_ok = abs(actual_vol - expected_vol) / expected_vol < 0.01
        face_ok = face_count == 5
        edge_ok = edge_count == 9
        vert_ok = vertex_count == 6
    
        print(f"[Step 1] xlen: {'PASS' if x_ok else 'MISMATCH'}")
        print(f"[Step 1] ylen: {'PASS' if y_ok else 'MISMATCH'}")
        print(f"[Step 1] zlen: {'PASS' if z_ok else 'MISMATCH'}")
        print(f"[Step 1] volume: {'PASS' if vol_ok else 'MISMATCH'}")
        print(f"[Step 1] faces: {'PASS' if face_ok else 'MISMATCH'}")
        print(f"[Step 1] edges: {'PASS' if edge_ok else 'MISMATCH'}")
        print(f"[Step 1] vertices: {'PASS' if vert_ok else 'MISMATCH'}")
    
        # --- Step 2: Verify face types ---
        planar_faces = result.faces("%Plane").size()
        print(f"[Step 2 - Face types] Planar faces: {planar_faces} (expected 5 — all faces of a prism are planar)")
        print(f"[Step 2 - Face types] {'PASS' if planar_faces == 5 else 'MISMATCH'}")
    
        # Check the two triangular faces (top and bottom)
        # Bottom face at z=0, top face at z=extrusion
        bottom_faces = result.faces("<Z").size()
        top_faces = result.faces(">Z").size()
        print(f"[Step 2 - Face types] Bottom faces (min Z): {bottom_faces} (expected 1)")
        print(f"[Step 2 - Face types] Top faces (max Z): {top_faces} (expected 1)")
        print(f"[Step 2 - Face types] Bottom: {'PASS' if bottom_faces == 1 else 'MISMATCH'}")
        print(f"[Step 2 - Face types] Top: {'PASS' if top_faces == 1 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - base) < TOL, \
            f"X extent: expected {base:.6f}, got {bb.xlen:.6f}"
        assert abs(bb.ylen - tri_height) < TOL, \
            f"Y extent: expected {tri_height:.6f}, got {bb.ylen:.6f}"
        assert abs(bb.zlen - extrusion) < TOL, \
            f"Z extent: expected {extrusion:.6f}, got {bb.zlen:.6f}"
    
        # Bounding box position checks
        assert abs(bb.xmin - (-half_base)) < TOL, \
            f"xmin: expected {-half_base:.6f}, got {bb.xmin:.6f}"
        assert abs(bb.xmax - half_base) < TOL, \
            f"xmax: expected {half_base:.6f}, got {bb.xmax:.6f}"
        assert abs(bb.ymin - 0.0) < TOL, \
            f"ymin: expected 0.0, got {bb.ymin:.6f}"
        assert abs(bb.ymax - tri_height) < TOL, \
            f"ymax: expected {tri_height:.6f}, got {bb.ymax:.6f}"
        assert abs(bb.zmin - 0.0) < TOL, \
            f"zmin: expected 0.0, got {bb.zmin:.6f}"
        assert abs(bb.zmax - extrusion) < TOL, \
            f"zmax: expected {extrusion:.6f}, got {bb.zmax:.6f}"
    
        # Volume check: V = 0.5 * base * height * extrusion
        expected_vol = 0.5 * base * tri_height * extrusion
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected ~{expected_vol:.8f}, got {actual_vol:.8f}"
    
        # Topology checks for a triangular prism
        assert result.faces().size() == 5, \
            f"Face count: expected 5, got {result.faces().size()}"
        assert result.edges().size() == 9, \
            f"Edge count: expected 9, got {result.edges().size()}"
        assert result.vertices().size() == 6, \
            f"Vertex count: expected 6, got {result.vertices().size()}"
    
        # All faces should be planar (no curved surfaces)
        assert result.faces("%Plane").size() == 5, \
            f"Planar face count: expected 5, got {result.faces('%Plane').size()}"
    
        # Base angle close to 90 degrees
        base_angle_deg = math.degrees(math.atan(tri_height / half_base))
        assert base_angle_deg > 85.0, \
            f"Base angle should be close to 90°, got {base_angle_deg:.4f}°"
        assert base_angle_deg < 90.0, \
            f"Base angle should be less than 90°, got {base_angle_deg:.4f}°"
    
        # Isosceles: check symmetry — center of mass X should be ~0
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, \
            f"Center of mass X should be ~0 (isosceles symmetry), got {com.x:.6f}"
    
        # Center of mass Y should be at 1/3 of triangle height (centroid)
        expected_com_y = tri_height / 3.0
        assert abs(com.y - expected_com_y) < TOL, \
            f"Center of mass Y: expected {expected_com_y:.6f}, got {com.y:.6f}"
    
        # Center of mass Z should be at half the extrusion
        expected_com_z = extrusion / 2.0
        assert abs(com.z - expected_com_z) < TOL, \
            f"Center of mass Z: expected {expected_com_z:.6f}, got {com.z:.6f}"
    
        print("\n[Final verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00670466/gpt_generated.stl')
