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
        side_length = 1.5       # side length of hexagon
        height = 0.016238       # extrusion height
    
        # Derived geometry for a regular hexagon with side length s:
        # circumradius R = s (vertex to center distance)
        # diameter (vertex-to-vertex) = 2 * R = 2 * s = 3.0
        # apothem (flat-to-center) = s * sqrt(3)/2
        # bounding box: xlen = 2*R = 3.0, ylen = 2*apothem = s*sqrt(3)
        circumradius = side_length          # R = s for regular hexagon
        diameter = 2.0 * circumradius       # = 3.0 (used for polygon() call)
        apothem = side_length * math.sqrt(3) / 2.0
    
        # Bounding box extents depend on orientation:
        # CadQuery polygon(6, diameter) with default orientation:
        # flat top/bottom → xlen = diameter = 3.0, ylen = 2*apothem ≈ 2.598076
        expected_xlen = diameter            # 3.0
        expected_ylen = 2.0 * apothem      # s * sqrt(3) ≈ 2.598076
        expected_zlen = height
    
        # Volume of hexagonal prism: V = (3*sqrt(3)/2) * s^2 * h
        expected_volume = (3.0 * math.sqrt(3) / 2.0) * (side_length ** 2) * height
    
        print(f"[Params] side_length={side_length}, height={height}")
        print(f"[Params] circumradius={circumradius:.6f}, diameter={diameter:.6f}")
        print(f"[Params] apothem={apothem:.6f}")
        print(f"[Params] expected_xlen={expected_xlen:.6f}, expected_ylen={expected_ylen:.6f}")
        print(f"[Params] expected_volume={expected_volume:.8f}")
    
        # --- Step 1: Create hexagonal profile and extrude ---
        result = (
            cq.Workplane("XY")
            .polygon(6, diameter)
            .extrude(height)
        )
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        face_count = result.faces().size()
        edge_count = result.edges().size()
        vertex_count = result.vertices().size()
    
        print(f"\n[Step 1 - Hexagonal Prism]")
        print(f"  BoundingBox: xlen={bb.xlen:.6f}, ylen={bb.ylen:.6f}, zlen={bb.zlen:.6f}")
        print(f"  Expected BB: xlen={expected_xlen:.6f}, ylen={expected_ylen:.6f}, zlen={expected_zlen:.6f}")
        print(f"  Volume: {vol:.8f}")
        print(f"  Expected Volume: {expected_volume:.8f}")
        print(f"  Face count: {face_count} (expected: 8 = 2 hex faces + 6 side faces)")
        print(f"  Edge count: {edge_count} (expected: 18 = 6 top + 6 bottom + 6 vertical)")
        print(f"  Vertex count: {vertex_count} (expected: 12 = 6 top + 6 bottom)")
    
        bb_x_ok = abs(bb.xlen - expected_xlen) < 0.001
        bb_y_ok = abs(bb.ylen - expected_ylen) < 0.001
        bb_z_ok = abs(bb.zlen - expected_zlen) < 0.001
        vol_ok = abs(vol - expected_volume) / expected_volume < 0.001
    
        print(f"  BB X: {'PASS' if bb_x_ok else f'MISMATCH: expected {expected_xlen:.6f}, got {bb.xlen:.6f}'}")
        print(f"  BB Y: {'PASS' if bb_y_ok else f'MISMATCH: expected {expected_ylen:.6f}, got {bb.ylen:.6f}'}")
        print(f"  BB Z: {'PASS' if bb_z_ok else f'MISMATCH: expected {expected_zlen:.6f}, got {bb.zlen:.6f}'}")
        print(f"  Volume: {'PASS' if vol_ok else f'MISMATCH: expected {expected_volume:.8f}, got {vol:.8f}'}")
        print(f"  Faces: {'PASS' if face_count == 8 else f'MISMATCH: expected 8, got {face_count}'}")
        print(f"  Edges: {'PASS' if edge_count == 18 else f'MISMATCH: expected 18, got {edge_count}'}")
        print(f"  Vertices: {'PASS' if vertex_count == 12 else f'MISMATCH: expected 12, got {vertex_count}'}")
    
        # --- Debug: Face type breakdown ---
        planar_faces = result.faces("%Plane").size()
        cyl_faces = result.faces("%Cylinder").size()
        print(f"\n[Step 1 - Face Types]")
        print(f"  Planar faces: {planar_faces} (expected: 8 = 2 hex + 6 sides)")
        print(f"  Cylindrical faces: {cyl_faces} (expected: 0)")
    
        # --- Debug: Top and bottom face check ---
        top_faces = result.faces(">Z").size()
        bot_faces = result.faces("<Z").size()
        print(f"\n[Step 1 - Face Positions]")
        print(f"  Top faces (>Z): {top_faces} (expected: 1)")
        print(f"  Bottom faces (<Z): {bot_faces} (expected: 1)")
        # Side faces = total - top - bottom
        side_face_count = face_count - top_faces - bot_faces
        print(f"  Side faces (total - top - bottom): {side_face_count} (expected: 6)")
    
        # --- Debug: Bounding box Z extents ---
        print(f"\n[Step 1 - Z extents]")
        print(f"  zmin={bb.zmin:.6f} (expected: 0.0)")
        print(f"  zmax={bb.zmax:.6f} (expected: {height:.6f})")
        print(f"  Z origin: {'PASS' if abs(bb.zmin) < 0.001 else f'MISMATCH: zmin={bb.zmin:.6f}'}")
        print(f"  Z top: {'PASS' if abs(bb.zmax - height) < 0.001 else f'MISMATCH: zmax={bb.zmax:.6f}'}")
    
        # --- Debug: Center of mass ---
        center = cq.Shape.centerOfMass(result.val())
        print(f"\n[Step 1 - Center of Mass]")
        print(f"  Center: ({center.x:.6f}, {center.y:.6f}, {center.z:.6f})")
        print(f"  Expected: (0.0, 0.0, {height/2:.6f})")
        cx_ok = abs(center.x) < 0.001
        cy_ok = abs(center.y) < 0.001
        cz_ok = abs(center.z - height / 2.0) < 0.001
        print(f"  CX: {'PASS' if cx_ok else f'MISMATCH: expected 0.0, got {center.x:.6f}'}")
        print(f"  CY: {'PASS' if cy_ok else f'MISMATCH: expected 0.0, got {center.y:.6f}'}")
        print(f"  CZ: {'PASS' if cz_ok else f'MISMATCH: expected {height/2:.6f}, got {center.z:.6f}'}")
    
        # --- Debug: Point containment ---
        # Center of prism should be inside
        mid_z = height / 2.0
        inside_pt = (0.0, 0.0, mid_z)
        outside_pt = (10.0, 10.0, 10.0)
        print(f"\n[Step 1 - Point Containment]")
        print(f"  Inside point {inside_pt}: {result.val().isInside(inside_pt)} (expected: True)")
        print(f"  Outside point {outside_pt}: {result.val().isInside(outside_pt)} (expected: False)")
    
        # --- Final object verification ---
        TOL = 0.001
        TOL_VOL_REL = 0.001  # 0.1% relative tolerance
    
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        # Bounding box checks
        # xlen = vertex-to-vertex = 2 * circumradius = diameter = 3.0
        # ylen = flat-to-flat = 2 * apothem = s * sqrt(3) ≈ 2.598076
        # zlen = extrusion height
        assert abs(bb.xlen - expected_xlen) < TOL, \
            f"BB xlen: expected {expected_xlen:.6f}, got {bb.xlen:.6f}"
        assert abs(bb.ylen - expected_ylen) < TOL, \
            f"BB ylen: expected {expected_ylen:.6f}, got {bb.ylen:.6f}"
        assert abs(bb.zlen - expected_zlen) < TOL, \
            f"BB zlen: expected {expected_zlen:.6f}, got {bb.zlen:.6f}"
    
        # Z extents (base at z=0, top at z=height)
        assert abs(bb.zmin) < TOL, \
            f"BB zmin: expected 0.0, got {bb.zmin:.6f}"
        assert abs(bb.zmax - height) < TOL, \
            f"BB zmax: expected {height:.6f}, got {bb.zmax:.6f}"
    
        # Volume check
        assert abs(vol - expected_volume) / expected_volume < TOL_VOL_REL, \
            f"Volume: expected {expected_volume:.8f}, got {vol:.8f}"
    
        # Face counts: 2 hexagonal faces (top + bottom) + 6 rectangular side faces = 8
        assert result.faces().size() == 8, \
            f"Total faces: expected 8, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 8, \
            f"Planar faces: expected 8, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, \
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        assert result.faces(">Z").size() == 1, \
            f"Top faces: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, \
            f"Bottom faces: expected 1, got {result.faces('<Z').size()}"
    
        # Edge counts: 6 top + 6 bottom + 6 vertical = 18
        assert result.edges().size() == 18, \
            f"Total edges: expected 18, got {result.edges().size()}"
    
        # Vertical edges (parallel to Z): 6
        assert result.edges("|Z").size() == 6, \
            f"Vertical edges: expected 6, got {result.edges('|Z').size()}"
    
        # Vertex counts: 6 top + 6 bottom = 12
        assert result.vertices().size() == 12, \
            f"Total vertices: expected 12, got {result.vertices().size()}"
    
        # Center of mass at (0, 0, height/2)
        center = cq.Shape.centerOfMass(result.val())
        assert abs(center.x) < TOL, \
            f"Center X: expected 0.0, got {center.x:.6f}"
        assert abs(center.y) < TOL, \
            f"Center Y: expected 0.0, got {center.y:.6f}"
        assert abs(center.z - height / 2.0) < TOL, \
            f"Center Z: expected {height/2.0:.6f}, got {center.z:.6f}"
    
        # Point inside check (center of prism should be inside)
        inside_point = (0.0, 0.0, height / 2.0)
        assert result.val().isInside(inside_point), \
            f"Point {inside_point} should be inside the prism"
    
        # Point outside check (far from prism should be outside)
        outside_point = (10.0, 10.0, 10.0)
        assert not result.val().isInside(outside_point), \
            f"Point {outside_point} should be outside the prism"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00009823/gpt_generated.stl')
