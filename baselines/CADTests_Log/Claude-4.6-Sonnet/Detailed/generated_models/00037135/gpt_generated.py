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
        # --- Step 1: Define the polyline points ---
        points = [
            (-0.05430806,  0.05735744),
            (-0.05430806, -0.05851911),
            (-0.04704762, -0.05851911),
            (-0.0383351,  -0.00217813),
            ( 0.00232334, -0.00217813),
            ( 0.0116167,  -0.06200412),
            ( 0.01742505, -0.06200412),
            ( 0.01452087,  0.01030982),
            (-0.02875133,  0.01030982),
            (-0.0450147,   0.05735744),
            (-0.05430806,  0.05735744),
        ]
    
        # --- Debug: Step 1 ---
        print(f"[Step 1 - Points] Number of points: {len(points)}")
        xs = [p[0] for p in points]
        ys = [p[1] for p in points]
        print(f"[Step 1 - Points] X range: [{min(xs):.6f}, {max(xs):.6f}]")
        print(f"[Step 1 - Points] Y range: [{min(ys):.6f}, {max(ys):.6f}]")
        print(f"[Step 1 - Points] Expected X span: ~{max(xs)-min(xs):.6f}")
        print(f"[Step 1 - Points] Expected Y span: ~{max(ys)-min(ys):.6f}")
    
        # --- Step 2: Create the 2D sketch and extrude ---
        # Use polyline to create the wire, close it, then extrude
        result = (
            cq.Workplane("XY")
            .polyline(points)
            .close()
            .extrude(0.1016)
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        face_count = result.faces().size()
        print(f"[Step 2 - Extrude] BoundingBox: x=[{bb.xmin:.6f}, {bb.xmax:.6f}] xlen={bb.xlen:.6f}")
        print(f"[Step 2 - Extrude] BoundingBox: y=[{bb.ymin:.6f}, {bb.ymax:.6f}] ylen={bb.ylen:.6f}")
        print(f"[Step 2 - Extrude] BoundingBox: z=[{bb.zmin:.6f}, {bb.zmax:.6f}] zlen={bb.zlen:.6f}")
        print(f"[Step 2 - Extrude] Volume: {vol:.8f}")
        print(f"[Step 2 - Extrude] Face count: {face_count}")
        print(f"[Step 2 - Extrude] Z extent matches 0.1016: {'PASS' if abs(bb.zlen - 0.1016) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] X extent matches point range: {'PASS' if abs(bb.xlen - (max(xs)-min(xs))) < 0.001 else 'MISMATCH'}")
    
        # --- Step 3: Scale by factor 7.38186180173805 ---
        scale_factor = 7.38186180173805
    
        # Get the solid and apply scaling
        solid = result.val()
    
        # Use CadQuery's built-in scale via matrix transformation
        # Scale about the origin using a transformation matrix
        scaled_solid = solid.scale(scale_factor)
    
        # Wrap back into a Workplane
        result_scaled = cq.Workplane("XY").add(scaled_solid)
    
        # --- Debug: Step 3 ---
        bb_s = result_scaled.val().BoundingBox()
        vol_s = result_scaled.val().Volume()
        print(f"[Step 3 - Scale] BoundingBox: xlen={bb_s.xlen:.6f}, ylen={bb_s.ylen:.6f}, zlen={bb_s.zlen:.6f}")
        print(f"[Step 3 - Scale] Volume: {vol_s:.6f}")
        expected_vol_s = vol * (scale_factor ** 3)
        print(f"[Step 3 - Scale] Expected volume: {expected_vol_s:.6f}")
        print(f"[Step 3 - Scale] Expected xlen: {bb.xlen * scale_factor:.6f}")
        print(f"[Step 3 - Scale] Expected zlen: {bb.zlen * scale_factor:.6f}")
        print(f"[Step 3 - Scale] Volume ratio check: {'PASS' if abs(vol_s/vol - scale_factor**3) < 0.01 else 'MISMATCH'}")
        print(f"[Step 3 - Scale] Z extent check: {'PASS' if abs(bb_s.zlen - bb.zlen * scale_factor) < 0.01 else 'MISMATCH'}")
    
        # --- Step 4: Rotate -90 degrees around X-axis ---
        # Rotation about X-axis by -90 degrees
        # Using rotate method: rotate(axisStartPoint, axisEndPoint, angleDegrees)
        solid_scaled = result_scaled.val()
    
        # Rotate -90° around X-axis (axis from origin along X direction)
        rotated_x = solid_scaled.rotate((0, 0, 0), (1, 0, 0), -90)
        result_rot_x = cq.Workplane("XY").add(rotated_x)
    
        # --- Debug: Step 4 ---
        bb_rx = result_rot_x.val().BoundingBox()
        print(f"[Step 4 - Rotate X-90] BoundingBox: xlen={bb_rx.xlen:.6f}, ylen={bb_rx.ylen:.6f}, zlen={bb_rx.zlen:.6f}")
        print(f"[Step 4 - Rotate X-90] x=[{bb_rx.xmin:.4f}, {bb_rx.xmax:.4f}]")
        print(f"[Step 4 - Rotate X-90] y=[{bb_rx.ymin:.4f}, {bb_rx.ymax:.4f}]")
        print(f"[Step 4 - Rotate X-90] z=[{bb_rx.zmin:.4f}, {bb_rx.zmax:.4f}]")
        # After -90° X rotation: Y -> Z, Z -> -Y
        # So old zlen becomes new ylen, old ylen becomes new zlen
        print(f"[Step 4 - Rotate X-90] xlen unchanged: {'PASS' if abs(bb_rx.xlen - bb_s.xlen) < 0.01 else 'MISMATCH'}")
    
        # --- Step 5: Rotate -90 degrees around Z-axis ---
        solid_rot_x = result_rot_x.val()
        rotated_z = solid_rot_x.rotate((0, 0, 0), (0, 0, 1), -90)
        result_final = cq.Workplane("XY").add(rotated_z)
    
        # --- Debug: Step 5 ---
        bb_f = result_final.val().BoundingBox()
        vol_f = result_final.val().Volume()
        print(f"[Step 5 - Rotate Z-90] BoundingBox: xlen={bb_f.xlen:.6f}, ylen={bb_f.ylen:.6f}, zlen={bb_f.zlen:.6f}")
        print(f"[Step 5 - Rotate Z-90] x=[{bb_f.xmin:.4f}, {bb_f.xmax:.4f}]")
        print(f"[Step 5 - Rotate Z-90] y=[{bb_f.ymin:.4f}, {bb_f.ymax:.4f}]")
        print(f"[Step 5 - Rotate Z-90] z=[{bb_f.zmin:.4f}, {bb_f.zmax:.4f}]")
        print(f"[Step 5 - Rotate Z-90] Volume: {vol_f:.6f}")
        print(f"[Step 5 - Rotate Z-90] Volume preserved: {'PASS' if abs(vol_f - vol_s) / vol_s < 0.01 else 'MISMATCH'}")
        print(f"[Step 5 - Rotate Z-90] Face count: {result_final.faces().size()}")
    
        # --- Final object verification ---
        TOL = 0.01
        TOL_REL = 0.02  # 2% relative tolerance
    
        bb_final = result_final.val().BoundingBox()
        vol_final = result_final.val().Volume()
    
        # Volume should be preserved through rotations (same as after scaling)
        assert abs(vol_final - vol_s) / vol_s < TOL_REL, \
            f"Volume after rotations: expected ~{vol_s:.6f}, got {vol_final:.6f}"
    
        # Volume should be scale_factor^3 times original
        assert abs(vol_final - expected_vol_s) / expected_vol_s < TOL_REL, \
            f"Scaled volume: expected ~{expected_vol_s:.6f}, got {vol_final:.6f}"
    
        # The bounding box dimensions (as a set) should match the scaled pre-rotation bbox dims
        # After two 90° rotations, dimensions get permuted
        # Original scaled dims: xlen_s, ylen_s, zlen_s
        # After -90° X: xlen unchanged, ylen<->zlen swap with sign change
        # After -90° Z: xlen<->ylen swap with sign change
        # The set of {xlen, ylen, zlen} should be preserved (just permuted)
        scaled_dims = sorted([bb_s.xlen, bb_s.ylen, bb_s.zlen])
        final_dims = sorted([bb_final.xlen, bb_final.ylen, bb_final.zlen])
        for i, (sd, fd) in enumerate(zip(scaled_dims, final_dims)):
            assert abs(sd - fd) < TOL, \
                f"Dimension {i}: scaled dim {sd:.6f} != final dim {fd:.6f} (after rotation permutation)"
    
        # Face count should be preserved through scale and rotation
        assert result_final.faces().size() == face_count, \
            f"Face count: expected {face_count}, got {result_final.faces().size()}"
    
        # The object should have positive volume
        assert vol_final > 0, f"Volume must be positive, got {vol_final}"
    
        # Z extent should be positive (object has height)
        assert bb_final.zlen > 0, f"Z extent must be positive, got {bb_final.zlen}"
    
        print(f"\n[Final Verification] All assertions PASSED")
        print(f"[Final Verification] Final bbox: {bb_final.xlen:.4f} x {bb_final.ylen:.4f} x {bb_final.zlen:.4f}")
        print(f"[Final Verification] Final volume: {vol_final:.6f}")
    
        return result_final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00037135/gpt_generated.stl')
