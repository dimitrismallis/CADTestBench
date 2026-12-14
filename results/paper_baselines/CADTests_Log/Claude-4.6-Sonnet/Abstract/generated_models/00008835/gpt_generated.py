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
        square_size = 50.0
        extrusion_height = 100.0
    
        # --- Step 1: Create a 2D square profile (50 x 50 mm) on the XY plane ---
        square_profile = cq.Workplane("XY").rect(square_size, square_size)
    
        # --- Debug: Step 1 ---
        wire_count = square_profile.wires().size()
        stack_size = square_profile.size()
        print(f"[Step 1 - Square Profile] Wire count: {wire_count} (expected: 1)")
        print(f"[Step 1 - Square Profile] Stack size: {stack_size} (expected: 1 pending wire)")
        print(f"[Step 1 - Square Profile] {'PASS' if wire_count == 1 else 'MISMATCH: wire count wrong'}")
    
        # --- Step 2: Extrude the square profile extensively (100 mm tall) ---
        # Note: .extrude() from XY plane at Z=0 goes upward → solid occupies Z=[0, 100]
        result = square_profile.extrude(extrusion_height)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = square_size * square_size * extrusion_height
        face_count = result.faces().size()
    
        # Extrusion from Z=0 upward: bottom at Z=0, top at Z=extrusion_height
        expected_zmin = 0.0
        expected_zmax = extrusion_height
        expected_top_z = extrusion_height        # top face center Z
        expected_bot_z = 0.0                     # bottom face center Z
        expected_com_z = extrusion_height / 2.0  # center of mass Z
    
        print(f"\n[Step 2 - Extrusion] BoundingBox:")
        print(f"  xlen = {bb.xlen:.4f} (expected: {square_size:.4f})")
        print(f"  ylen = {bb.ylen:.4f} (expected: {square_size:.4f})")
        print(f"  zlen = {bb.zlen:.4f} (expected: {extrusion_height:.4f})")
        print(f"  zmin = {bb.zmin:.4f} (expected: {expected_zmin:.4f})")
        print(f"  zmax = {bb.zmax:.4f} (expected: {expected_zmax:.4f})")
        print(f"[Step 2 - Extrusion] Volume: {vol:.4f} (expected: {expected_vol:.4f})")
        print(f"[Step 2 - Extrusion] Face count: {face_count} (expected: 6)")
        print(f"[Step 2 - Extrusion] BBox X: {'PASS' if abs(bb.xlen - square_size) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Extrusion] BBox Y: {'PASS' if abs(bb.ylen - square_size) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Extrusion] BBox Z: {'PASS' if abs(bb.zlen - extrusion_height) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Extrusion] BBox Zmin: {'PASS' if abs(bb.zmin - expected_zmin) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Extrusion] BBox Zmax: {'PASS' if abs(bb.zmax - expected_zmax) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Extrusion] Volume: {'PASS' if abs(vol - expected_vol) < 0.1 else 'MISMATCH'}")
        print(f"[Step 2 - Extrusion] Faces: {'PASS' if face_count == 6 else 'MISMATCH'}")
    
        # --- Debug: Step 2 continued — face type breakdown ---
        planar_faces = result.faces("%Plane").size()
        top_face_area = result.faces(">Z").val().Area()
        bot_face_area = result.faces("<Z").val().Area()
        top_face_z = result.faces(">Z").val().Center().z
        bot_face_z = result.faces("<Z").val().Center().z
    
        print(f"\n[Step 2 - Face Details] Planar faces: {planar_faces} (expected: 6)")
        print(f"[Step 2 - Face Details] Top face area: {top_face_area:.4f} (expected: {square_size**2:.4f})")
        print(f"[Step 2 - Face Details] Bottom face area: {bot_face_area:.4f} (expected: {square_size**2:.4f})")
        print(f"[Step 2 - Face Details] Top face Z center: {top_face_z:.4f} (expected: {expected_top_z:.4f})")
        print(f"[Step 2 - Face Details] Bottom face Z center: {bot_face_z:.4f} (expected: {expected_bot_z:.4f})")
        print(f"[Step 2 - Face Details] Planar faces: {'PASS' if planar_faces == 6 else 'MISMATCH'}")
        print(f"[Step 2 - Face Details] Top face area: {'PASS' if abs(top_face_area - square_size**2) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Face Details] Bottom face area: {'PASS' if abs(bot_face_area - square_size**2) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Face Details] Top face Z: {'PASS' if abs(top_face_z - expected_top_z) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Face Details] Bottom face Z: {'PASS' if abs(bot_face_z - expected_bot_z) < 0.01 else 'MISMATCH'}")
    
        # --- Debug: Step 2 continued — edge analysis ---
        edge_count = result.edges().size()
        vertical_edges = result.edges("|Z").size()
        top_edges = result.edges(">Z").size()
        print(f"\n[Step 2 - Edge Details] Total edges: {edge_count} (expected: 12)")
        print(f"[Step 2 - Edge Details] Vertical edges (|Z): {vertical_edges} (expected: 4)")
        print(f"[Step 2 - Edge Details] Top edges (>Z): {top_edges} (expected: 4)")
        print(f"[Step 2 - Edge Details] Edges: {'PASS' if edge_count == 12 else 'MISMATCH'}")
        print(f"[Step 2 - Edge Details] Vertical edges: {'PASS' if vertical_edges == 4 else 'MISMATCH'}")
    
        # --- Debug: Step 2 continued — vertex analysis ---
        vertex_count = result.vertices().size()
        print(f"\n[Step 2 - Vertex Details] Total vertices: {vertex_count} (expected: 8)")
        print(f"[Step 2 - Vertex Details] Vertices: {'PASS' if vertex_count == 8 else 'MISMATCH'}")
    
        # --- Debug: Step 2 continued — center of mass ---
        com = cq.Shape.centerOfMass(result.val())
        print(f"\n[Step 2 - Center of Mass] CoM: ({com.x:.4f}, {com.y:.4f}, {com.z:.4f})")
        print(f"[Step 2 - Center of Mass] Expected: (0.0000, 0.0000, {expected_com_z:.4f})")
        print(f"[Step 2 - Center of Mass] CoM X: {'PASS' if abs(com.x) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Center of Mass] CoM Y: {'PASS' if abs(com.y) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Center of Mass] CoM Z: {'PASS' if abs(com.z - expected_com_z) < 0.01 else 'MISMATCH'}")
    
        # --- Debug: Step 2 continued — isInside checks ---
        # Solid occupies X=[-25,25], Y=[-25,25], Z=[0,100]
        pt_center_solid = (0, 0, 50)       # center of solid → inside
        pt_corner_outside = (30, 30, 50)   # outside in XY → outside
        pt_above_solid = (0, 0, 110)       # above top face → outside
        pt_below_solid = (0, 0, -10)       # below bottom face → outside
        pt_on_bottom = (0, 0, 0)           # on bottom face → boundary (may be True)
    
        inside_center = result.val().isInside(pt_center_solid)
        inside_corner = result.val().isInside(pt_corner_outside)
        inside_above = result.val().isInside(pt_above_solid)
        inside_below = result.val().isInside(pt_below_solid)
    
        print(f"\n[Step 2 - isInside] Center of solid {pt_center_solid}: {inside_center} (expected: True)")
        print(f"[Step 2 - isInside] Corner outside {pt_corner_outside}: {inside_corner} (expected: False)")
        print(f"[Step 2 - isInside] Above solid {pt_above_solid}: {inside_above} (expected: False)")
        print(f"[Step 2 - isInside] Below solid {pt_below_solid}: {inside_below} (expected: False)")
        print(f"[Step 2 - isInside] Center: {'PASS' if inside_center else 'MISMATCH'}")
        print(f"[Step 2 - isInside] Corner outside: {'PASS' if not inside_corner else 'MISMATCH'}")
        print(f"[Step 2 - isInside] Above solid: {'PASS' if not inside_above else 'MISMATCH'}")
        print(f"[Step 2 - isInside] Below solid: {'PASS' if not inside_below else 'MISMATCH'}")
    
        # =========================================================================
        # --- Final object verification ---
        # =========================================================================
        TOL = 0.01
        VOL_TOL_FRAC = 0.001  # 0.1% tolerance on volume
    
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = square_size * square_size * extrusion_height
    
        # Bounding box dimensions
        assert abs(bb.xlen - square_size) < TOL, \
            f"BBox X: expected {square_size}, got {bb.xlen:.6f}"
        assert abs(bb.ylen - square_size) < TOL, \
            f"BBox Y: expected {square_size}, got {bb.ylen:.6f}"
        assert abs(bb.zlen - extrusion_height) < TOL, \
            f"BBox Z: expected {extrusion_height}, got {bb.zlen:.6f}"
    
        # Bounding box position: extrusion from Z=0 upward
        assert abs(bb.zmin - 0.0) < TOL, \
            f"BBox Zmin: expected 0.0, got {bb.zmin:.6f}"
        assert abs(bb.zmax - extrusion_height) < TOL, \
            f"BBox Zmax: expected {extrusion_height}, got {bb.zmax:.6f}"
    
        # Volume
        assert abs(vol - expected_vol) / expected_vol < VOL_TOL_FRAC, \
            f"Volume: expected {expected_vol:.4f}, got {vol:.4f}"
    
        # Face count (6 faces for a rectangular prism)
        assert result.faces().size() == 6, \
            f"Face count: expected 6, got {result.faces().size()}"
    
        # All faces are planar
        assert result.faces("%Plane").size() == 6, \
            f"Planar face count: expected 6, got {result.faces('%Plane').size()}"
    
        # Edge count (12 edges for a rectangular prism)
        assert result.edges().size() == 12, \
            f"Edge count: expected 12, got {result.edges().size()}"
    
        # Vertical edges (4 edges parallel to Z)
        assert result.edges("|Z").size() == 4, \
            f"Vertical edge count: expected 4, got {result.edges('|Z').size()}"
    
        # Vertex count (8 vertices for a rectangular prism)
        assert result.vertices().size() == 8, \
            f"Vertex count: expected 8, got {result.vertices().size()}"
    
        # Top and bottom face areas equal square_size^2
        top_area = result.faces(">Z").val().Area()
        bot_area = result.faces("<Z").val().Area()
        assert abs(top_area - square_size**2) < TOL, \
            f"Top face area: expected {square_size**2:.4f}, got {top_area:.4f}"
        assert abs(bot_area - square_size**2) < TOL, \
            f"Bottom face area: expected {square_size**2:.4f}, got {bot_area:.4f}"
    
        # Top face at Z=extrusion_height, bottom face at Z=0
        top_z = result.faces(">Z").val().Center().z
        bot_z = result.faces("<Z").val().Center().z
        assert abs(top_z - extrusion_height) < TOL, \
            f"Top face Z center: expected {extrusion_height:.4f}, got {top_z:.4f}"
        assert abs(bot_z - 0.0) < TOL, \
            f"Bottom face Z center: expected 0.0, got {bot_z:.4f}"
    
        # Center of mass at (0, 0, extrusion_height/2)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, \
            f"CoM X: expected 0.0, got {com.x:.6f}"
        assert abs(com.y) < TOL, \
            f"CoM Y: expected 0.0, got {com.y:.6f}"
        assert abs(com.z - extrusion_height / 2.0) < TOL, \
            f"CoM Z: expected {extrusion_height/2.0:.4f}, got {com.z:.6f}"
    
        # isInside checks
        assert result.val().isInside((0, 0, 50)), \
            "isInside: center of solid (0,0,50) should be inside"
        assert not result.val().isInside((30, 30, 50)), \
            "isInside: point (30,30,50) should be outside (beyond XY bounds)"
        assert not result.val().isInside((0, 0, 110)), \
            "isInside: point (0,0,110) should be outside (above solid)"
        assert not result.val().isInside((0, 0, -10)), \
            "isInside: point (0,0,-10) should be outside (below solid)"
    
        # Solid count
        assert result.solids().size() == 1, \
            f"Solid count: expected 1, got {result.solids().size()}"
    
        print("\n[Final Verification] ALL ASSERTIONS PASSED ✓")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00008835/gpt_generated.stl')
