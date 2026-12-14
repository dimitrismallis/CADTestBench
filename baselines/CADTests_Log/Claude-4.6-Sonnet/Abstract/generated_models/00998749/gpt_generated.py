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
        W = 80.0          # base width (X) — width = 2 × height
        H = 40.0          # base height/depth (Y)
        base_depth = 3.0  # base extrusion depth (Z)
        wall_t = 4.0      # wall thickness
        wall_h = 20.0     # wall extrusion height
        fillet_r = 1.5    # inner corner fillet radius
    
        inner_W = W - 2 * wall_t   # 72
        inner_H = H - 2 * wall_t   # 32
    
        # --- Step 1: Base plate (rectangle W x H, extruded to base_depth) ---
        base = cq.Workplane("XY").rect(W, H).extrude(base_depth)
    
        # --- Debug: Step 1 ---
        bb = base.val().BoundingBox()
        vol = base.val().Volume()
        expected_vol = W * H * base_depth
        print(f"[Step 1 - Base] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base] Expected: {W} x {H} x {base_depth}")
        print(f"[Step 1 - Base] Volume: {vol:.2f}, Expected: {expected_vol:.2f}")
        print(f"[Step 1 - Base] Faces: {base.faces().size()} (expected 6 for a box)")
        print(f"[Step 1 - Base] {'PASS' if abs(bb.xlen - W) < 0.01 and abs(bb.ylen - H) < 0.01 and abs(bb.zlen - base_depth) < 0.01 else 'MISMATCH: base dimensions wrong'}")
    
        # --- Step 2: Wall sketch on top face using two concentric rectangles ---
        # Outer rectangle: W x H (matches base footprint)
        # Inner rectangle: (W - 2*wall_t) x (H - 2*wall_t)
        # The sketch represents the annular wall cross-section
        print(f"[Step 2 - Sketch] Outer rect: {W} x {H}")
        print(f"[Step 2 - Sketch] Inner rect: {inner_W} x {inner_H}")
        print(f"[Step 2 - Sketch] Wall thickness: {wall_t}")
        print(f"[Step 2 - Sketch] Fillet radius: {fillet_r}")
    
        # Build wall sketch: outer rect minus inner rect
        wall_sketch = (
            cq.Sketch()
            .rect(W, H)
            .rect(inner_W, inner_H, mode="s")
        )
    
        # --- Step 3: Extrude walls on top of base ---
        result = (
            base
            .faces(">Z")
            .workplane()
            .placeSketch(wall_sketch)
            .extrude(wall_h)
        )
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        total_z = base_depth + wall_h
        # Volume = base solid + wall annulus extruded
        base_vol = W * H * base_depth
        wall_vol = (W * H - inner_W * inner_H) * wall_h
        expected_total_vol = base_vol + wall_vol
        print(f"[Step 3 - Walls extruded] BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - Walls extruded] Expected: {W} x {H} x {total_z}")
        print(f"[Step 3 - Walls extruded] Volume: {vol3:.2f}, Expected ~{expected_total_vol:.2f}")
        print(f"[Step 3 - Walls extruded] Faces: {result.faces().size()}")
        print(f"[Step 3 - Walls extruded] Cylindrical faces: {result.faces('%Cylinder').size()}")
        print(f"[Step 3 - Walls extruded] {'PASS' if abs(bb3.xlen - W) < 0.5 and abs(bb3.ylen - H) < 0.5 and abs(bb3.zlen - total_z) < 0.5 else 'MISMATCH: wall dimensions wrong'}")
    
        # --- Step 4: Apply fillet to all 4 inner vertical edges ---
        # Inner vertical edges are at the corners of the inner rectangle:
        # (±inner_W/2, ±inner_H/2) = (±36, ±16)
        # Outer vertical edges are at (±W/2, ±H/2) = (±40, ±20)
        # Strategy: collect inner vertical edges by checking their center position
    
        # Find all vertical edges
        all_v_edges = result.edges("|Z").vals()
        print(f"[Step 4 - Before fillet] Total vertical edges: {len(all_v_edges)}")
    
        # Identify inner corner edges (not at outer boundary)
        inner_edge_centers = []
        for edge in all_v_edges:
            c = edge.Center()
            at_outer_x = abs(abs(c.x) - W/2) < 0.5
            at_outer_y = abs(abs(c.y) - H/2) < 0.5
            is_outer = at_outer_x and at_outer_y
            print(f"  Edge center: ({c.x:.2f}, {c.y:.2f}, {c.z:.2f}) -> {'OUTER' if is_outer else 'INNER'}")
            if not is_outer:
                inner_edge_centers.append((c.x, c.y))
    
        print(f"[Step 4] Inner vertical edges found: {len(inner_edge_centers)} (expected 4)")
    
        # Apply fillet to inner vertical edges using a custom selector approach
        # We'll use the NearestToPointSelector for each inner corner
        from cadquery import selectors
    
        # Inner corner positions
        inner_corners = [
            ( inner_W/2,  inner_H/2),
            (-inner_W/2,  inner_H/2),
            ( inner_W/2, -inner_H/2),
            (-inner_W/2, -inner_H/2),
        ]
    
        # Select inner vertical edges by filtering
        # Use a compound selector approach: select edges near each inner corner
        # We'll build a list of edges to fillet
        edges_to_fillet = []
        for edge in result.edges("|Z").vals():
            c = edge.Center()
            for (cx, cy) in inner_corners:
                if abs(c.x - cx) < 0.5 and abs(c.y - cy) < 0.5:
                    edges_to_fillet.append(edge)
                    break
    
        print(f"[Step 4] Edges selected for fillet: {len(edges_to_fillet)} (expected 4)")
    
        # Apply fillet using the direct edge selection
        if len(edges_to_fillet) == 4:
            result = result.edges(
                selectors.BoxSelector(
                    (-inner_W/2 - 0.1, -inner_H/2 - 0.1, -0.1),
                    ( inner_W/2 + 0.1,  inner_H/2 + 0.1, total_z + 0.1),
                    boundingbox=True
                )
            ).edges("|Z").fillet(fillet_r)
        else:
            print("[Step 4] WARNING: Could not find 4 inner edges, skipping fillet")
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        vol4 = result.val().Volume()
        faces4 = result.faces().size()
        cyl_faces4 = result.faces('%Cylinder').size()
        print(f"[Step 4 - After fillet] BoundingBox: x={bb4.xlen:.2f}, y={bb4.ylen:.2f}, z={bb4.zlen:.2f}")
        print(f"[Step 4 - After fillet] Volume: {vol4:.2f}")
        print(f"[Step 4 - After fillet] Faces: {faces4}")
        print(f"[Step 4 - After fillet] Cylindrical faces (from fillets): {cyl_faces4} (expected 4)")
        print(f"[Step 4 - After fillet] {'PASS' if cyl_faces4 >= 4 else 'MISMATCH: expected 4 cylindrical fillet faces'}")
    
        # --- Debug: Open box check ---
        # The box should be open on top (inner cavity visible from above)
        # Check that a point inside the cavity is NOT inside the solid
        cavity_point = (0.0, 0.0, base_depth + wall_h / 2)  # center of cavity
        is_inside = result.val().isInside(cavity_point)
        print(f"[Open box check] Point in cavity {cavity_point}: isInside={is_inside} (expected False for open box)")
    
        # Check top faces
        top_faces = result.faces(">Z")
        print(f"[Open box check] Top faces: {top_faces.size()} (expected 2: two wall-top annular faces with fillet)")
    
        # --- Final object verification ---
        TOL = 0.5
        bb_final = result.val().BoundingBox()
        total_z_expected = base_depth + wall_h
    
        assert abs(bb_final.xlen - W) < TOL, \
            f"X dimension: expected {W}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - H) < TOL, \
            f"Y dimension: expected {H}, got {bb_final.ylen}"
        assert abs(bb_final.zlen - total_z_expected) < TOL, \
            f"Z dimension: expected {total_z_expected}, got {bb_final.zlen}"
    
        # Width should be 2× height
        assert abs(bb_final.xlen / bb_final.ylen - 2.0) < 0.05, \
            f"Width should be 2x height: got ratio {bb_final.xlen/bb_final.ylen:.3f}"
    
        # Z starts at 0
        assert abs(bb_final.zmin) < TOL, \
            f"Z min should be ~0, got {bb_final.zmin}"
        assert abs(bb_final.zmax - total_z_expected) < TOL, \
            f"Z max should be ~{total_z_expected}, got {bb_final.zmax}"
    
        # Volume check: base + walls minus fillet material (allow 2% tolerance)
        base_vol = W * H * base_depth
        wall_vol = (W * H - inner_W * inner_H) * wall_h
        expected_vol_total = base_vol + wall_vol
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol_total) / expected_vol_total < 0.02, \
            f"Volume: expected ~{expected_vol_total:.1f}, got {actual_vol:.1f}"
    
        # Cavity point should NOT be inside the solid (open box)
        assert not result.val().isInside(cavity_point), \
            f"Cavity point {cavity_point} should be outside solid (open box)"
    
        # Should have cylindrical faces from inner corner fillets
        assert result.faces('%Cylinder').size() >= 4, \
            f"Expected at least 4 cylindrical fillet faces, got {result.faces('%Cylinder').size()}"
    
        # Should have vertical edges (walls)
        assert result.edges("|Z").size() >= 8, \
            f"Expected at least 8 vertical edges, got {result.edges('|Z').size()}"
    
        print(f"[Final] All assertions PASSED")
        print(f"[Final] Object: {bb_final.xlen:.1f} x {bb_final.ylen:.1f} x {bb_final.zlen:.1f} mm")
        print(f"[Final] Volume: {actual_vol:.2f} mm³")
        print(f"[Final] Base depth: {base_depth}mm, Wall height: {wall_h}mm, Wall thickness: {wall_t}mm")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00998749/gpt_generated.stl')
