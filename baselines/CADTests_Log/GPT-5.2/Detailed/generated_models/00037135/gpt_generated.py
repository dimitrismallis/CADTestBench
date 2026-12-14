import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def _bb_info(shape):
        bb = shape.BoundingBox()
        return bb, (bb.xlen, bb.ylen, bb.zlen)
    
    def create_cad() -> cq.Workplane:
        # -----------------------
        # Parameters / constants
        # -----------------------
        pts_m = [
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
    
        m_to_mm = 1000.0
        pts = [(x * m_to_mm, y * m_to_mm) for (x, y) in pts_m]
    
        extrude = 0.1016 * m_to_mm  # 101.6 mm
        scale_factor = 7.38186180173805
        TOL = 1e-6
    
        # Precompute 2D extents from input points (for expected BB)
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        xlen_2d = max(xs) - min(xs)
        ylen_2d = max(ys) - min(ys)
    
        # -----------------------
        # Step 1: Create a closed wire from the polyline (letter 'h' outline)
        # -----------------------
        wire_wp = cq.Workplane("XY").polyline(pts).close().wire()
    
        # --- Debug: Step 1 ---
        print("[Step 1 - Wire] Created polyline and closed it into a wire")
        print(f"[Step 1 - Wire] Point count: {len(pts)} (expected 11)")
        print(f"[Step 1 - Wire] Closure check (first==last): {pts[0] == pts[-1]} (expected True)")
        print(f"[Step 1 - Wire] Expected 2D extents (mm): xlen={xlen_2d:.6f}, ylen={ylen_2d:.6f}")
        print(f"[Step 1 - Wire] Edges selected: {wire_wp.edges().size()} (expected > 0)")
        print(f"[Step 1 - Wire] {'PASS' if (pts[0]==pts[-1] and xlen_2d>0 and ylen_2d>0 and wire_wp.edges().size()>0) else 'MISMATCH: wire not created/closed'}")
    
        # -----------------------
        # Step 2: Extrude the closed profile along +Z
        #   Use toPending() so the wire becomes the pending wire for extrude.
        # -----------------------
        solid0 = wire_wp.toPending().extrude(extrude)
    
        # --- Debug: Step 2 ---
        s0 = solid0.val()
        bb0, (x0, y0, z0) = _bb_info(s0)
        print("[Step 2 - Extrude] Extruded wire into solid")
        print(f"[Step 2 - Extrude] BoundingBox (mm): x={x0:.6f}, y={y0:.6f}, z={z0:.6f} (expected z={extrude:.6f})")
        print(f"[Step 2 - Extrude] Volume (mm^3): {s0.Volume():.6f} (expected > 0)")
        print(f"[Step 2 - Extrude] Faces total: {solid0.faces().size()} (expected >= 6)")
        print(f"[Step 2 - Extrude] Planar faces: {solid0.faces('%Plane').size()} (expected == total faces)")
        print(f"[Step 2 - Extrude] {'PASS' if (abs(z0-extrude)<TOL and s0.Volume()>0) else 'MISMATCH: bad extrusion'}")
    
        # -----------------------
        # Step 3: Scale uniformly
        # -----------------------
        scaled_shape = s0.scale(scale_factor)
        solid1 = cq.Workplane("XY").newObject([scaled_shape])
    
        # --- Debug: Step 3 ---
        s1 = solid1.val()
        bb1, (x1, y1, z1) = _bb_info(s1)
        v0 = s0.Volume()
        v1 = s1.Volume()
        v_expected1 = v0 * (scale_factor ** 3)
        print("[Step 3 - Scale] Scaled solid uniformly")
        print(f"[Step 3 - Scale] Factor: {scale_factor}")
        print(f"[Step 3 - Scale] BB (mm): x={x1:.6f}, y={y1:.6f}, z={z1:.6f}")
        print(f"[Step 3 - Scale] Expected BB (mm): x~{x0*scale_factor:.6f}, y~{y0*scale_factor:.6f}, z~{z0*scale_factor:.6f}")
        print(f"[Step 3 - Scale] Volume (mm^3): {v1:.6f}, expected ~{v_expected1:.6f}")
        print(f"[Step 3 - Scale] {'PASS' if abs(v1-v_expected1)/v_expected1 < 1e-9 else 'MISMATCH: volume scaling'}")
    
        # -----------------------
        # Step 4: Rotate -90 about X, then -90 about Z
        # -----------------------
        result = (
            solid1
            .rotate((0, 0, 0), (1, 0, 0), -90)
            .rotate((0, 0, 0), (0, 0, 1), -90)
        )
    
        # --- Debug: Step 4 ---
        sf = result.val()
        bbF, (xF, yF, zF) = _bb_info(sf)
        print("[Step 4 - Rotate] Applied rotations (-90° about X, then -90° about Z)")
        print(f"[Step 4 - Rotate] BB (mm): x={xF:.6f}, y={yF:.6f}, z={zF:.6f}")
        print(f"[Step 4 - Rotate] Volume (mm^3): {sf.Volume():.6f} (expected unchanged from scaled)")
        print(f"[Step 4 - Rotate] Faces: {result.faces().size()}, Planar faces: {result.faces('%Plane').size()}")
        print(f"[Step 4 - Rotate] {'PASS' if abs(sf.Volume()-v1)/v1 < 1e-9 else 'MISMATCH: rotation changed volume'}")
    
        # -----------------------
        # --- Final object verification ---
        # -----------------------
        # Expected extents before rotation:
        xS = xlen_2d * scale_factor
        yS = ylen_2d * scale_factor
        zS = extrude * scale_factor
    
        # After rotations (-90 about X, then -90 about Z):
        # Final extents should be (zS, xS, yS)
        expected_x = zS
        expected_y = xS
        expected_z = yS
    
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Bounding box checks
        assert abs(xF - expected_x) < 1e-6, f"Final X extent: expected {expected_x}, got {xF}"
        assert abs(yF - expected_y) < 1e-6, f"Final Y extent: expected {expected_y}, got {yF}"
        assert abs(zF - expected_z) < 1e-6, f"Final Z extent: expected {expected_z}, got {zF}"
    
        # Volume scaling and invariance under rotation
        v_final = sf.Volume()
        assert abs(v_final - v_expected1) / v_expected1 < 1e-9, (
            f"Final volume: expected {v_expected1}, got {v_final}"
        )
    
        # Face sanity: pure extrusion of a planar wire should yield all planar faces
        n_faces = result.faces().size()
        n_planar = result.faces("%Plane").size()
        assert n_faces >= 6, f"Expected at least 6 faces, got {n_faces}"
        assert n_planar == n_faces, f"Expected all faces planar, planar={n_planar} total={n_faces}"
    
        # Finite center of mass
        com = cq.Shape.centerOfMass(sf)
        assert all(math.isfinite(v) for v in (com.x, com.y, com.z)), f"Center of mass not finite: {com}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00037135/gpt_generated.stl')
