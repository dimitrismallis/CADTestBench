import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    import numpy as np
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        base = 1.19143
        height = 0.85714
        extrude_h = 0.085714
        fillet_r = 0.094286
        outer_d = 0.214604
        outer_r = outer_d / 2  # 0.107302
        hole_d = 0.094286
        hole_r = hole_d / 2    # 0.047143
    
        # Triangle vertices (centered at base midpoint at y=0):
        bx = base / 2   # 0.595715
        by = 0.0
        tx = 0.0
        ty = height      # 0.85714
    
        print(f"[Params] base={base}, height={height}, extrude_h={extrude_h}")
        print(f"[Params] fillet_r={fillet_r}, outer_r={outer_r}, hole_r={hole_r}")
        print(f"[Params] Bottom-left=({-bx},{by}), Bottom-right=({bx},{by}), Top=({tx},{ty})")
    
        # --- Step 1: Compute truncated triangle geometry ---
        # Truncate near top: flat edge at y_cut = height - outer_r
        y_cut = height - outer_r  # ~0.74984
        # At y_cut, the x positions on left/right sides of the triangle:
        # Left side: from (-bx, 0) to (0, height)
        # x_left(y) = -bx + bx*(y/height) = bx*(y/height - 1)
        # x_right(y) = bx*(1 - y/height)
        x_cut = bx * (1.0 - y_cut / height)  # half-width at cut level
    
        print(f"[Step 1] y_cut={y_cut:.5f}, x_cut={x_cut:.5f}")
        print(f"[Step 1] Flat edge from ({-x_cut:.5f},{y_cut:.5f}) to ({x_cut:.5f},{y_cut:.5f})")
    
        # --- Step 2: Build the truncated triangle profile using Sketch API ---
        # Vertices of truncated triangle (CCW):
        # BL = (-bx, 0), BR = (bx, 0), TR = (x_cut, y_cut), TL = (-x_cut, y_cut)
        s = (
            cq.Sketch()
            .segment((-bx, by), (bx, by))             # base
            .segment((bx, by), (x_cut, y_cut))         # right side
            .segment((x_cut, y_cut), (-x_cut, y_cut))  # top flat edge
            .segment((-x_cut, y_cut), (-bx, by))       # left side
            .assemble(tag="face")
            .reset()
            .vertices("<Y")                             # bottom vertices only
            .fillet(fillet_r)
        )
    
        print(f"[Step 2 - Profile] Sketch created with truncated triangle + bottom fillets")
    
        # --- Step 3: Add holes near each corner ---
        # Place holes inset from corners by outer_r
        inset = outer_r
    
        # Bottom-left hole center (inset from corner)
        bl_hole = (-bx + inset, by + inset)
        # Bottom-right hole center
        br_hole = (bx - inset, by + inset)
        # Top hole center (near flat edge center, inset below y_cut)
        top_hole = (0.0, y_cut - inset)
    
        print(f"[Step 3] Hole positions: BL={bl_hole}, BR={br_hole}, Top={top_hole}")
    
        s = (
            s.reset()
            .push([bl_hole, br_hole, top_hole])
            .circle(hole_r, mode="s")
        )
    
        print(f"[Step 3 - Holes] Added 3 circular holes of radius {hole_r:.5f}")
    
        # --- Step 4: Extrude the sketch ---
        result = cq.Workplane("XY").placeSketch(s).extrude(extrude_h)
    
        # --- Debug: Step 4 ---
        bb = result.val().BoundingBox()
        vol_after_extrude = result.val().Volume()
        print(f"[Step 4 - Extrude] BoundingBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 4 - Extrude] Expected z~{extrude_h:.5f}")
        print(f"[Step 4 - Extrude] Volume: {vol_after_extrude:.6f}")
        print(f"[Step 4 - Extrude] Faces: {result.faces().size()}")
        # After fillet, xlen ~ base - 2*fillet_r
        expected_xlen = base - 2 * fillet_r
        print(f"[Step 4 - Extrude] Expected xlen~{expected_xlen:.5f} (base minus 2 fillets)")
        print(f"[Step 4 - Extrude] {'PASS' if abs(bb.zlen - extrude_h) < 0.001 else 'MISMATCH: z height wrong'}")
        print(f"[Step 4 - Extrude] {'PASS' if abs(bb.ylen - y_cut) < 0.01 else 'MISMATCH: y extent wrong'}")
    
        # --- Step 5: Rectangular cutout from top flat edge ---
        # Cut a rectangular notch from the top flat edge (face at max Y)
        rect_w = x_cut * 0.8    # width of rectangular cut
        rect_depth = outer_r * 0.5  # depth into the body
    
        print(f"[Step 5] Rect cut: width={rect_w:.5f}, depth={rect_depth:.5f} at y={y_cut:.5f}")
    
        result = (
            result
            .faces(">Y")
            .workplane()
            .center(0, extrude_h / 2)
            .rect(rect_w, extrude_h)
            .cutBlind(-rect_depth)
        )
    
        # --- Debug: Step 5 ---
        bb = result.val().BoundingBox()
        vol_after_rect = result.val().Volume()
        print(f"[Step 5 - Rect cut] BoundingBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 5 - Rect cut] Volume: {vol_after_rect:.6f}")
        print(f"[Step 5 - Rect cut] Faces: {result.faces().size()}")
        print(f"[Step 5 - Rect cut] {'PASS' if vol_after_rect < vol_after_extrude else 'MISMATCH: volume should decrease'}")
    
        # --- Step 6: Cylindrical hole near base center ---
        # Cut a cylindrical hole near the base center, slightly above base
        cyl_center_y = by + outer_r  # y position of hole center in sketch coords
    
        # The workplane center after faces(">Z").workplane() is at the centroid of the top face
        # We need to offset from that centroid to reach (0, cyl_center_y)
        # Centroid of truncated triangle (approximate): y_centroid ~ y_cut/3 (rough)
        # Use the actual bounding box center for offset calculation
        bb_before = result.val().BoundingBox()
        centroid_y = (bb_before.ymin + bb_before.ymax) / 2.0
        offset_y = cyl_center_y - centroid_y
    
        print(f"[Step 6] Cyl hole: center_y={cyl_center_y:.5f}, centroid_y={centroid_y:.5f}, offset_y={offset_y:.5f}")
    
        result = (
            result
            .faces(">Z")
            .workplane()
            .center(0, offset_y)
            .hole(hole_d)
        )
    
        # --- Debug: Step 6 ---
        bb = result.val().BoundingBox()
        vol_after_cyl = result.val().Volume()
        print(f"[Step 6 - Cyl hole] BoundingBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 6 - Cyl hole] Volume: {vol_after_cyl:.6f}")
        print(f"[Step 6 - Cyl hole] Faces: {result.faces().size()}")
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 6 - Cyl hole] Cylindrical faces: {cyl_faces}")
        print(f"[Step 6 - Cyl hole] {'PASS' if cyl_faces >= 1 else 'MISMATCH: no cylindrical faces'}")
        print(f"[Step 6 - Cyl hole] {'PASS' if vol_after_cyl < vol_after_rect else 'MISMATCH: volume should decrease'}")
    
        # --- Step 7: Rotate and translate ---
        # Rotate 90 degrees about X axis, then translate so object sits above XY plane
        result = (
            result
            .rotate((0, 0, 0), (1, 0, 0), 90)
            .translate((0, 0, extrude_h / 2))
        )
    
        # --- Debug: Step 7 ---
        bb = result.val().BoundingBox()
        print(f"[Step 7 - Transform] BoundingBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 7 - Transform] Center: {result.val().Center()}")
        print(f"[Step 7 - Transform] Volume: {result.val().Volume():.6f}")
    
        # After 90° rotation about X: original Y -> Z, original Z -> -Y
        # xlen stays the same, ylen becomes original zlen, zlen becomes original ylen
        bb_final = result.val().BoundingBox()
        print(f"\n[Final] BoundingBox: xlen={bb_final.xlen:.5f}, ylen={bb_final.ylen:.5f}, zlen={bb_final.zlen:.5f}")
        print(f"[Final] Volume: {result.val().Volume():.6f}")
        print(f"[Final] Faces: {result.faces().size()}")
        print(f"[Final] Cylindrical faces: {result.faces('%Cylinder').size()}")
        print(f"[Final] Planar faces: {result.faces('%Plane').size()}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        # After rotation (90° about X):
        # xlen: original xlen (base minus 2 fillets) ~ base - 2*fillet_r
        expected_xlen_final = base - 2 * fillet_r  # ~1.00286
        actual_xlen = bb_final.xlen
        print(f"[Final] Expected xlen~{expected_xlen_final:.5f}, got {actual_xlen:.5f}")
        assert abs(actual_xlen - expected_xlen_final) < TOL * 2, \
            f"X extent: expected ~{expected_xlen_final:.5f} (base-2*fillet_r), got {actual_xlen:.5f}"
    
        # ylen: original zlen = extrude_h
        actual_ylen = bb_final.ylen
        print(f"[Final] Expected ylen~{extrude_h:.5f}, got {actual_ylen:.5f}")
        assert abs(actual_ylen - extrude_h) < TOL, \
            f"Y extent (extrude after rotation): expected ~{extrude_h:.5f}, got {actual_ylen:.5f}"
    
        # zlen: original ylen = y_cut (truncated height)
        actual_zlen = bb_final.zlen
        print(f"[Final] Expected zlen~{y_cut:.5f}, got {actual_zlen:.5f}")
        assert abs(actual_zlen - y_cut) < TOL, \
            f"Z extent (truncated height after rotation): expected ~{y_cut:.5f}, got {actual_zlen:.5f}"
    
        # Volume: positive and less than full triangle * extrude_h
        full_tri_vol = 0.5 * base * height * extrude_h
        actual_vol = result.val().Volume()
        assert actual_vol > 0, f"Volume must be positive, got {actual_vol}"
        assert actual_vol < full_tri_vol, \
            f"Volume {actual_vol:.6f} should be less than full triangle {full_tri_vol:.6f}"
    
        # Cylindrical faces (from holes)
        n_cyl = result.faces("%Cylinder").size()
        assert n_cyl >= 1, f"Expected cylindrical faces, got {n_cyl}"
    
        # Planar faces
        n_plane = result.faces("%Plane").size()
        assert n_plane >= 4, f"Expected at least 4 planar faces, got {n_plane}"
    
        print("\n[Final] All assertions PASSED")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00998356/gpt_generated.stl')
