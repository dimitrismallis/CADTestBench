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
        bottom_width = 80.0   # length of the bottom (longer parallel side)
        top_width    = 40.0   # length of the top (shorter parallel side)
        trap_height  = 30.0   # perpendicular height between parallel sides
        thickness    = 10.0   # extrusion depth (Z direction)
    
        # Derived: half-widths
        bw2 = bottom_width / 2.0   # 40
        tw2 = top_width    / 2.0   # 20
        th2 = trap_height  / 2.0   # 15
    
        # Leg length (for verification)
        leg_length = math.sqrt((bw2 - tw2)**2 + trap_height**2)
        print(f"[Params] bottom={bottom_width}, top={top_width}, height={trap_height}, thickness={thickness}")
        print(f"[Params] Leg length = {leg_length:.4f} (expected: {math.sqrt(20**2 + 30**2):.4f})")
    
        # Centroid Y of trapezoid measured from bottom edge:
        #   y_c_from_bottom = h * (2*top + bottom) / (3*(top + bottom))
        # In our coordinate system bottom edge is at y = -th2, so:
        y_com_expected = -th2 + trap_height * (2.0 * top_width + bottom_width) / (3.0 * (top_width + bottom_width))
        z_com_expected = thickness / 2.0
        print(f"[Params] Expected CoM: (0.0000, {y_com_expected:.4f}, {z_com_expected:.4f})")
    
        # --- Step 1: Draw the isosceles trapezoid profile as a closed wire ---
        # Vertices (centered in X, bottom at y=-th2, top at y=+th2):
        #   BL=(-40,-15), BR=(40,-15), TR=(20,15), TL=(-20,15)
        result = (
            cq.Workplane("XY")
            .moveTo(-bw2, -th2)          # Bottom-left
            .lineTo( bw2, -th2)          # Bottom-right
            .lineTo( tw2,  th2)          # Top-right
            .lineTo(-tw2,  th2)          # Top-left
            .close()                     # back to Bottom-left
        )
    
        # --- Debug: Step 1 ---
        wire_count = result.wires().size()
        print(f"[Step 1 - Profile] Wire count: {wire_count} (expected: 1)")
        edge_count = result.edges().size()
        print(f"[Step 1 - Profile] Edge count: {edge_count} (expected: 4)")
        print(f"[Step 1 - Profile] {'PASS' if wire_count == 1 and edge_count == 4 else 'MISMATCH: wire/edge count wrong'}")
    
        # --- Step 2: Extrude the profile to create a 3D solid ---
        result = result.extrude(thickness)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected:    x={bottom_width:.2f}, y={trap_height:.2f}, z={thickness:.2f}")
        print(f"[Step 2 - Extrude] xmin={bb.xmin:.2f}, xmax={bb.xmax:.2f}")
        print(f"[Step 2 - Extrude] ymin={bb.ymin:.2f}, ymax={bb.ymax:.2f}")
        print(f"[Step 2 - Extrude] zmin={bb.zmin:.2f}, zmax={bb.zmax:.2f}")
        bb_pass = (abs(bb.xlen - bottom_width) < 0.01 and
                   abs(bb.ylen - trap_height)  < 0.01 and
                   abs(bb.zlen - thickness)    < 0.01)
        print(f"[Step 2 - Extrude] BBox {'PASS' if bb_pass else 'MISMATCH'}")
    
        # Volume of a trapezoid prism = 0.5*(b1+b2)*h * thickness
        expected_vol = 0.5 * (bottom_width + top_width) * trap_height * thickness
        actual_vol   = result.val().Volume()
        print(f"[Step 2 - Extrude] Volume: {actual_vol:.4f} (expected: {expected_vol:.4f})")
        print(f"[Step 2 - Extrude] Volume {'PASS' if abs(actual_vol - expected_vol) < 0.1 else 'MISMATCH'}")
    
        face_count = result.faces().size()
        print(f"[Step 2 - Extrude] Face count: {face_count} (expected: 6 for a prism with trapezoidal cross-section)")
        print(f"[Step 2 - Extrude] {'PASS' if face_count == 6 else 'MISMATCH: face count wrong'}")
    
        # --- Step 3: Verify symmetry (center of mass) ---
        com = cq.Shape.centerOfMass(result.val())
        print(f"[Step 3 - Symmetry] Center of mass: ({com.x:.4f}, {com.y:.4f}, {com.z:.4f})")
        print(f"[Step 3 - Symmetry] Expected CoM:   (0.0000, {y_com_expected:.4f}, {z_com_expected:.4f})")
        print(f"[Step 3 - Symmetry] X symmetry {'PASS' if abs(com.x) < 0.01 else 'MISMATCH'}")
        print(f"[Step 3 - Symmetry] Y CoM {'PASS' if abs(com.y - y_com_expected) < 0.01 else 'MISMATCH'}")
        print(f"[Step 3 - Symmetry] Z CoM {'PASS' if abs(com.z - z_com_expected) < 0.01 else 'MISMATCH'}")
    
        # --- Step 4: Check edge lengths ---
        all_edges = result.edges().vals()
        edge_lengths = sorted([e.Length() for e in all_edges])
        print(f"[Step 4 - Edges] All edge lengths (sorted): {[f'{l:.4f}' for l in edge_lengths]}")
        print(f"[Step 4 - Edges] Expected: 4x{thickness:.4f}, 4x{leg_length:.4f}, 2x{top_width:.4f}, 2x{bottom_width:.4f}")
    
        # Count edges by expected length
        n_thick  = sum(1 for l in edge_lengths if abs(l - thickness)    < 0.01)
        n_leg    = sum(1 for l in edge_lengths if abs(l - leg_length)   < 0.01)
        n_top    = sum(1 for l in edge_lengths if abs(l - top_width)    < 0.01)
        n_bottom = sum(1 for l in edge_lengths if abs(l - bottom_width) < 0.01)
        print(f"[Step 4 - Edges] thickness edges: {n_thick} (expected 4) {'PASS' if n_thick==4 else 'MISMATCH'}")
        print(f"[Step 4 - Edges] leg edges:       {n_leg}   (expected 4) {'PASS' if n_leg==4   else 'MISMATCH'}")
        print(f"[Step 4 - Edges] top edges:       {n_top}   (expected 2) {'PASS' if n_top==2   else 'MISMATCH'}")
        print(f"[Step 4 - Edges] bottom edges:    {n_bottom} (expected 2) {'PASS' if n_bottom==2 else 'MISMATCH'}")
    
        # --- Step 5: Verify isosceles property — legs are equal ---
        leg_edges = [e for e in all_edges if abs(e.Length() - leg_length) < 0.01]
        leg_lengths_actual = [e.Length() for e in leg_edges]
        print(f"[Step 5 - Isosceles] Leg lengths: {[f'{l:.4f}' for l in leg_lengths_actual]}")
        all_equal = all(abs(l - leg_length) < 0.01 for l in leg_lengths_actual)
        print(f"[Step 5 - Isosceles] All legs equal {'PASS' if all_equal else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        # Bounding box dimensions
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - bottom_width) < TOL, \
            f"X extent: expected {bottom_width}, got {bb.xlen}"
        assert abs(bb.ylen - trap_height) < TOL, \
            f"Y extent: expected {trap_height}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, \
            f"Z extent: expected {thickness}, got {bb.zlen}"
    
        # Bounding box position (centered in X, bottom at -th2, top at +th2)
        assert abs(bb.xmin - (-bw2)) < TOL, \
            f"xmin: expected {-bw2}, got {bb.xmin}"
        assert abs(bb.xmax - bw2) < TOL, \
            f"xmax: expected {bw2}, got {bb.xmax}"
        assert abs(bb.ymin - (-th2)) < TOL, \
            f"ymin: expected {-th2}, got {bb.ymin}"
        assert abs(bb.ymax - th2) < TOL, \
            f"ymax: expected {th2}, got {bb.ymax}"
        assert abs(bb.zmin - 0.0) < TOL, \
            f"zmin: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - thickness) < TOL, \
            f"zmax: expected {thickness}, got {bb.zmax}"
    
        # Volume: trapezoid area * thickness
        expected_vol = 0.5 * (bottom_width + top_width) * trap_height * thickness
        actual_vol   = result.val().Volume()
        assert abs(actual_vol - expected_vol) < 0.1, \
            f"Volume: expected {expected_vol:.4f}, got {actual_vol:.4f}"
    
        # Face count: 6 faces (2 trapezoidal + 4 rectangular sides)
        assert result.faces().size() == 6, \
            f"Face count: expected 6, got {result.faces().size()}"
    
        # All faces should be planar
        assert result.faces("%Plane").size() == 6, \
            f"Planar face count: expected 6, got {result.faces('%Plane').size()}"
    
        # Edge count: 12 edges total
        assert result.edges().size() == 12, \
            f"Edge count: expected 12, got {result.edges().size()}"
    
        # Vertex count: 8 vertices
        assert result.vertices().size() == 8, \
            f"Vertex count: expected 8, got {result.vertices().size()}"
    
        # Symmetry: center of mass x ≈ 0
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, \
            f"CoM X symmetry: expected 0, got {com.x}"
    
        # CoM Y matches trapezoid centroid formula
        assert abs(com.y - y_com_expected) < TOL, \
            f"CoM Y: expected {y_com_expected:.4f}, got {com.y:.4f}"
    
        # CoM Z ≈ thickness/2
        assert abs(com.z - thickness / 2.0) < TOL, \
            f"CoM Z: expected {thickness/2.0}, got {com.z}"
    
        # Isosceles: 4 leg edges of equal length
        leg_edges = [e for e in result.edges().vals()
                     if abs(e.Length() - leg_length) < TOL]
        assert len(leg_edges) == 4, \
            f"Leg edge count: expected 4 edges of length {leg_length:.4f}, got {len(leg_edges)}"
    
        # Bottom edges (length = bottom_width)
        bottom_edges = [e for e in result.edges().vals()
                        if abs(e.Length() - bottom_width) < TOL]
        assert len(bottom_edges) == 2, \
            f"Bottom edge count: expected 2 edges of length {bottom_width}, got {len(bottom_edges)}"
    
        # Top edges (length = top_width)
        top_edges = [e for e in result.edges().vals()
                     if abs(e.Length() - top_width) < TOL]
        assert len(top_edges) == 2, \
            f"Top edge count: expected 2 edges of length {top_width}, got {len(top_edges)}"
    
        # Thickness edges (length = thickness)
        thick_edges = [e for e in result.edges().vals()
                       if abs(e.Length() - thickness) < TOL]
        assert len(thick_edges) == 4, \
            f"Thickness edge count: expected 4 edges of length {thickness}, got {len(thick_edges)}"
    
        # Isosceles check: the two leg faces (slanted rectangles) have equal area
        # Each leg face area = leg_length * thickness
        leg_face_area = leg_length * thickness
        leg_faces = [f for f in result.faces().vals()
                     if abs(f.Area() - leg_face_area) < 0.1]
        assert len(leg_faces) == 2, \
            f"Leg face count: expected 2 faces of area {leg_face_area:.4f}, got {len(leg_faces)}"
    
        print("\n[Final Verification] ALL ASSERTIONS PASSED ✓")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00520570/gpt_generated.stl')
