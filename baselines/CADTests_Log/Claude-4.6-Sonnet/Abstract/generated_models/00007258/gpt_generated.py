import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        length = 120.0   # X dimension (long)
        width  = 15.0    # Y dimension (narrow)
        height = 80.0    # Z dimension (tall)
    
        # --- Step 1: Create the rectangular prism ---
        result = cq.Workplane("XY").box(length, width, height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        face_count = result.faces().size()
        edge_count = result.edges().size()
        vertex_count = result.vertices().size()
        expected_vol = length * width * height
    
        print(f"[Step 1 - Rectangular Prism] BoundingBox:")
        print(f"  xlen = {bb.xlen:.4f}  (expected {length})")
        print(f"  ylen = {bb.ylen:.4f}  (expected {width})")
        print(f"  zlen = {bb.zlen:.4f}  (expected {height})")
        print(f"[Step 1 - Rectangular Prism] Volume: {vol:.4f}  (expected {expected_vol:.4f})")
        print(f"[Step 1 - Rectangular Prism] Faces:    {face_count}  (expected 6 for a box)")
        print(f"[Step 1 - Rectangular Prism] Edges:    {edge_count}  (expected 12 for a box)")
        print(f"[Step 1 - Rectangular Prism] Vertices: {vertex_count}  (expected 8 for a box)")
    
        x_ok  = abs(bb.xlen - length) < 0.01
        y_ok  = abs(bb.ylen - width)  < 0.01
        z_ok  = abs(bb.zlen - height) < 0.01
        v_ok  = abs(vol - expected_vol) < 0.01
        f_ok  = face_count == 6
        e_ok  = edge_count == 12
        vt_ok = vertex_count == 8
    
        print(f"[Step 1 - Rectangular Prism] X dim:    {'PASS' if x_ok  else 'MISMATCH'}")
        print(f"[Step 1 - Rectangular Prism] Y dim:    {'PASS' if y_ok  else 'MISMATCH'}")
        print(f"[Step 1 - Rectangular Prism] Z dim:    {'PASS' if z_ok  else 'MISMATCH'}")
        print(f"[Step 1 - Rectangular Prism] Volume:   {'PASS' if v_ok  else 'MISMATCH'}")
        print(f"[Step 1 - Rectangular Prism] Faces:    {'PASS' if f_ok  else 'MISMATCH'}")
        print(f"[Step 1 - Rectangular Prism] Edges:    {'PASS' if e_ok  else 'MISMATCH'}")
        print(f"[Step 1 - Rectangular Prism] Vertices: {'PASS' if vt_ok else 'MISMATCH'}")
    
        # --- Debug: Proportions check ---
        # Verify the shape is indeed long (X >> Y), tall (Z >> Y), and narrow (Y is smallest)
        is_long   = bb.xlen > 4 * bb.ylen   # X is at least 4× the narrow dimension
        is_tall   = bb.zlen > 4 * bb.ylen   # Z is at least 4× the narrow dimension
        is_narrow = bb.ylen < bb.xlen and bb.ylen < bb.zlen
        print(f"[Step 1 - Proportions] Long  (X >> Y): {'PASS' if is_long   else 'MISMATCH'} (ratio {bb.xlen/bb.ylen:.2f}x)")
        print(f"[Step 1 - Proportions] Tall  (Z >> Y): {'PASS' if is_tall   else 'MISMATCH'} (ratio {bb.zlen/bb.ylen:.2f}x)")
        print(f"[Step 1 - Proportions] Narrow (Y min): {'PASS' if is_narrow else 'MISMATCH'}")
    
        # --- Debug: Center of mass ---
        center = cq.Shape.centerOfMass(result.val())
        print(f"[Step 1 - Center of Mass] ({center.x:.4f}, {center.y:.4f}, {center.z:.4f})  (expected ~0, 0, 0)")
        com_ok = abs(center.x) < 0.01 and abs(center.y) < 0.01 and abs(center.z) < 0.01
        print(f"[Step 1 - Center of Mass] {'PASS' if com_ok else 'MISMATCH'}")
    
        # --- Debug: Face types ---
        planar_faces = result.faces("%Plane").size()
        print(f"[Step 1 - Face Types] Planar faces: {planar_faces}  (expected 6 — all faces are planar)")
        print(f"[Step 1 - Face Types] {'PASS' if planar_faces == 6 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        # Bounding box dimensions
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - length) < TOL, \
            f"X length: expected {length}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - width) < TOL, \
            f"Y width: expected {width}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - height) < TOL, \
            f"Z height: expected {height}, got {bb.zlen:.4f}"
    
        # Volume
        expected_vol = length * width * height
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) < TOL, \
            f"Volume: expected {expected_vol:.4f}, got {actual_vol:.4f}"
    
        # Topology counts (a simple box has 6 faces, 12 edges, 8 vertices)
        assert result.faces().size() == 6, \
            f"Face count: expected 6, got {result.faces().size()}"
        assert result.edges().size() == 12, \
            f"Edge count: expected 12, got {result.edges().size()}"
        assert result.vertices().size() == 8, \
            f"Vertex count: expected 8, got {result.vertices().size()}"
    
        # All faces must be planar (no curved surfaces)
        assert result.faces("%Plane").size() == 6, \
            f"Planar face count: expected 6, got {result.faces('%Plane').size()}"
    
        # Proportions: long and tall relative to narrow
        assert bb.xlen > 4 * bb.ylen, \
            f"Not long enough: X={bb.xlen:.2f} should be > 4 × Y={bb.ylen:.2f}"
        assert bb.zlen > 4 * bb.ylen, \
            f"Not tall enough: Z={bb.zlen:.2f} should be > 4 × Y={bb.ylen:.2f}"
        assert bb.ylen < bb.xlen and bb.ylen < bb.zlen, \
            f"Not narrow: Y={bb.ylen:.2f} should be smallest dimension"
    
        # Center of mass at origin (box is centered by default)
        center = cq.Shape.centerOfMass(result.val())
        assert abs(center.x) < TOL, f"CoM X: expected 0, got {center.x:.4f}"
        assert abs(center.y) < TOL, f"CoM Y: expected 0, got {center.y:.4f}"
        assert abs(center.z) < TOL, f"CoM Z: expected 0, got {center.z:.4f}"
    
        # Bounding box extents are symmetric about origin
        assert abs(bb.xmin + bb.xmax) < TOL, \
            f"X not symmetric: xmin={bb.xmin:.4f}, xmax={bb.xmax:.4f}"
        assert abs(bb.ymin + bb.ymax) < TOL, \
            f"Y not symmetric: ymin={bb.ymin:.4f}, ymax={bb.ymax:.4f}"
        assert abs(bb.zmin + bb.zmax) < TOL, \
            f"Z not symmetric: zmin={bb.zmin:.4f}, zmax={bb.zmax:.4f}"
    
        # Spot-check: a point at the center should be inside the solid
        assert result.val().isInside((0, 0, 0)), \
            "Center point (0,0,0) should be inside the solid"
    
        # Spot-check: a point outside the bounding box should NOT be inside
        assert not result.val().isInside((length, width, height)), \
            f"Point ({length},{width},{height}) should be outside the solid"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00007258/gpt_generated.stl')
