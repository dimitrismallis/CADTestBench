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
        d1 = 40.0   # horizontal diagonal (full length)
        d2 = 30.0   # vertical diagonal (full length)
        extrude_h = 20.0
    
        half_d1 = d1 / 2  # 20
        half_d2 = d2 / 2  # 15
    
        side_len = math.sqrt(half_d1**2 + half_d2**2)
        print(f"[Params] Rhombus diagonals: d1={d1}, d2={d2}")
        print(f"[Params] Half-diagonals: {half_d1}, {half_d2}")
        print(f"[Params] Side length: {side_len:.4f} (expected 25.0)")
        print(f"[Params] Rhombus area: {(d1 * d2) / 2:.2f} (expected 600.0)")
        print(f"[Params] Expected volume: {(d1 * d2) / 2 * extrude_h:.2f} (expected 12000.0)")
    
        # --- Step 1: Create the rhombus profile as a closed wire ---
        result = (
            cq.Workplane("XY")
            .moveTo(half_d1, 0)
            .lineTo(0, half_d2)
            .lineTo(-half_d1, 0)
            .lineTo(0, -half_d2)
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire_count = result.wires().size()
        print(f"\n[Step 1 - Rhombus Profile] Wire count: {wire_count} (expected: 1)")
        print(f"[Step 1 - Rhombus Profile] {'PASS' if wire_count == 1 else 'MISMATCH: wire count wrong'}")
    
        # --- Step 2: Extrude the rhombus profile ---
        result = result.extrude(extrude_h)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        face_count = result.faces().size()
        edge_count = result.edges().size()
        vertex_count = result.vertices().size()
    
        print(f"\n[Step 2 - Extrude] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 2 - Extrude] Expected BBox: x={d1:.1f}, y={d2:.1f}, z={extrude_h:.1f}")
        print(f"[Step 2 - Extrude] BBox PASS: {abs(bb.xlen - d1) < 0.01 and abs(bb.ylen - d2) < 0.01 and abs(bb.zlen - extrude_h) < 0.01}")
    
        expected_vol = (d1 * d2 / 2) * extrude_h
        print(f"\n[Step 2 - Extrude] Volume: {vol:.4f} (expected: {expected_vol:.4f})")
        print(f"[Step 2 - Extrude] Volume PASS: {abs(vol - expected_vol) < 0.01}")
    
        print(f"\n[Step 2 - Extrude] Face count: {face_count}")
        print(f"[Step 2 - Extrude] Edge count: {edge_count}")
        print(f"[Step 2 - Extrude] Vertex count: {vertex_count}")
    
        planar_faces = result.faces("%Plane").size()
        print(f"\n[Step 2 - Extrude] Planar faces: {planar_faces}")
    
        top_face_count = result.faces(">Z").size()
        bot_face_count = result.faces("<Z").size()
        print(f"[Step 2 - Extrude] Top face count (>Z): {top_face_count}")
        print(f"[Step 2 - Extrude] Bottom face count (<Z): {bot_face_count}")
    
        print(f"\n[Step 2 - Extrude] BBox xmin={bb.xmin:.4f}, xmax={bb.xmax:.4f}")
        print(f"[Step 2 - Extrude] BBox ymin={bb.ymin:.4f}, ymax={bb.ymax:.4f}")
        print(f"[Step 2 - Extrude] BBox zmin={bb.zmin:.4f}, zmax={bb.zmax:.4f}")
    
        com = cq.Shape.centerOfMass(result.val())
        print(f"\n[Step 2 - Extrude] Center of mass: ({com.x:.4f}, {com.y:.4f}, {com.z:.4f})")
        print(f"[Step 2 - Extrude] Expected CoM: (0.0, 0.0, {extrude_h/2:.1f})")
    
        # Print all edge lengths for diagnosis
        all_edges = result.edges().vals()
        print(f"\n[Step 2 - Extrude] All edge lengths ({len(all_edges)} edges):")
        for i, e in enumerate(all_edges):
            print(f"  Edge {i}: length={e.Length():.4f}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - d1) < TOL, f"BBox X: expected {d1}, got {bb.xlen}"
        assert abs(bb.ylen - d2) < TOL, f"BBox Y: expected {d2}, got {bb.ylen}"
        assert abs(bb.zlen - extrude_h) < TOL, f"BBox Z: expected {extrude_h}, got {bb.zlen}"
    
        # Bounding box extents
        assert abs(bb.xmin - (-half_d1)) < TOL, f"BBox xmin: expected {-half_d1}, got {bb.xmin}"
        assert abs(bb.xmax - half_d1) < TOL, f"BBox xmax: expected {half_d1}, got {bb.xmax}"
        assert abs(bb.ymin - (-half_d2)) < TOL, f"BBox ymin: expected {-half_d2}, got {bb.ymin}"
        assert abs(bb.ymax - half_d2) < TOL, f"BBox ymax: expected {half_d2}, got {bb.ymax}"
        assert abs(bb.zmin - 0.0) < TOL, f"BBox zmin: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - extrude_h) < TOL, f"BBox zmax: expected {extrude_h}, got {bb.zmax}"
    
        # Volume check
        expected_vol = (d1 * d2 / 2) * extrude_h
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) < TOL, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # Face count: 4 side faces + 1 top + 1 bottom = 6
        assert result.faces().size() == 6, f"Face count: expected 6, got {result.faces().size()}"
    
        # All faces should be planar
        assert result.faces("%Plane").size() == 6, f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
    
        # Edge count: 4 top + 4 bottom + 4 lateral = 12
        assert result.edges().size() == 12, f"Edge count: expected 12, got {result.edges().size()}"
    
        # Vertex count: 4 top + 4 bottom = 8
        assert result.vertices().size() == 8, f"Vertex count: expected 8, got {result.vertices().size()}"
    
        # Top and bottom faces
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        # Center of mass
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"CoM X: expected 0.0, got {com.x}"
        assert abs(com.y) < TOL, f"CoM Y: expected 0.0, got {com.y}"
        assert abs(com.z - extrude_h / 2) < TOL, f"CoM Z: expected {extrude_h/2}, got {com.z}"
    
        # Side length check via top face edges (all 4 should be 25mm)
        top_edges = result.faces(">Z").edges().vals()
        for i, e in enumerate(top_edges):
            elen = e.Length()
            assert abs(elen - side_len) < TOL, f"Top edge {i} length: expected {side_len}, got {elen}"
    
        bot_edges = result.faces("<Z").edges().vals()
        for i, e in enumerate(bot_edges):
            elen = e.Length()
            assert abs(elen - side_len) < TOL, f"Bottom edge {i} length: expected {side_len}, got {elen}"
    
        # Lateral edges should be extrude_h = 20mm long
        # Lateral edges are parallel to Z
        lat_edges = result.edges("|Z").vals()
        print(f"\n[Final] Lateral edges (|Z): {len(lat_edges)}")
        for i, e in enumerate(lat_edges):
            elen = e.Length()
            assert abs(elen - extrude_h) < TOL, f"Lateral edge {i} length: expected {extrude_h}, got {elen}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00038438/gpt_generated.stl')
