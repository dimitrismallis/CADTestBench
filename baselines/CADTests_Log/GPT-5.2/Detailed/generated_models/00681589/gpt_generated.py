import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def _bb_dims(shape):
        bb = shape.BoundingBox()
        return bb.xlen, bb.ylen, bb.zlen, bb
    
    def create_cad() -> cq.Workplane:
        # Parameters from prompt
        pts_raw = [
            (0.0, 0.07722659),
            (0.01489577, 0.03904715),
            (0.07129721, 0.03904715),
            (0.01778815, 0.01070181),
            (0.05105054, -0.0378901),
            (0.0, -0.0083879),
            (-0.0539429, -0.03470857),
            (-0.02183747, 0.006074),
            (-0.07071871, 0.02429601),
            (-0.01865585, 0.036444),
            (0.0, 0.0772265),
        ]
        h = 0.0634998086654784
        s = 9.711714302145034
        TOL = 1e-5
    
        # Force exact closure to first point to avoid micro-gaps (robust face creation)
        pts = list(pts_raw[:-1])
        pts.append(pts_raw[0])
    
        # --- Step 1: Create closed wire and face ---
        wire_wp = cq.Workplane("XY").polyline(pts).close().wire()
        wire = wire_wp.val()
        face = cq.Face.makeFromWires(wire)
        star_face_wp = cq.Workplane("XY").newObject([face])
    
        # --- Debug: Step 1 ---
        xlen1, ylen1, zlen1, bb1 = _bb_dims(face)
        cx1 = (bb1.xmin + bb1.xmax) / 2.0
        cy1 = (bb1.ymin + bb1.ymax) / 2.0
        print(f"[Step 1 - Wire/Face] Wire edges: {wire_wp.edges().size()} (expected: {len(pts)-1})")
        print(f"[Step 1 - Wire/Face] Face area: {face.Area():.12f} (expected: > 0)")
        print(f"[Step 1 - Wire/Face] Face BB: x={xlen1:.12f}, y={ylen1:.12f}, z={zlen1:.12f} (expected z ~ 0)")
        print(f"[Step 1 - Wire/Face] Face BB center (x,y)=({cx1:.12f},{cy1:.12f}) (not necessarily 0,0)")
        print(f"[Step 1 - Wire/Face] Faces in WP: {star_face_wp.faces().size()} (expected: 1)")
        print("[Step 1 - Wire/Face] " + ("PASS" if face.Area() > 0 and zlen1 < 1e-9 else "MISMATCH: invalid/non-planar face"))
    
        # --- Step 2: Extrude face to height h ---
        star_solid = star_face_wp.extrude(h)
        solid2 = star_solid.val()
    
        # --- Debug: Step 2 ---
        xlen2, ylen2, zlen2, bb2 = _bb_dims(solid2)
        print(f"[Step 2 - Extrude] Solid BB: x={xlen2:.12f}, y={ylen2:.12f}, z={zlen2:.12f} (expected z ~ {h:.12f})")
        print(f"[Step 2 - Extrude] Solids: {star_solid.solids().size()} (expected: 1)")
        print(f"[Step 2 - Extrude] Faces: {star_solid.faces().size()} (expected: >= 6)")
        print(f"[Step 2 - Extrude] Volume: {solid2.Volume():.12f} (expected ~ area*h = {face.Area()*h:.12f})")
        print("[Step 2 - Extrude] " + ("PASS" if abs(zlen2 - h) < 1e-6 and star_solid.solids().size() == 1 else "MISMATCH: extrusion failed/height wrong"))
    
        # --- Step 3: Scale uniformly by factor s ---
        scaled_shape = solid2.scale(s)  # scale about global origin
        result = cq.Workplane("XY").newObject([scaled_shape])
        solid3 = result.val()
    
        # --- Debug: Step 3 ---
        xlen3, ylen3, zlen3, bb3 = _bb_dims(solid3)
        cx3 = (bb3.xmin + bb3.xmax) / 2.0
        cy3 = (bb3.ymin + bb3.ymax) / 2.0
        print(f"[Step 3 - Scale] Solid BB: x={xlen3:.12f}, y={ylen3:.12f}, z={zlen3:.12f}")
        print(f"[Step 3 - Scale] Expected z ~ {h*s:.12f}")
        print(f"[Step 3 - Scale] BB center (x,y)=({cx3:.12f},{cy3:.12f}) (should be ~ Step2 center scaled)")
        print(f"[Step 3 - Scale] Solids: {result.solids().size()} (expected: 1)")
        print(f"[Step 3 - Scale] Volume: {solid3.Volume():.12f} (expected ~ {solid2.Volume()*(s**3):.12f})")
        print("[Step 3 - Scale] " + ("PASS" if abs(zlen3 - h*s) < 1e-5 else "MISMATCH: scaled height wrong"))
    
        # --- Final object verification ---
        bbF = solid3.BoundingBox()
    
        # Solid count
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Height check (extrude height scaled)
        expected_z = h * s
        assert abs(bbF.zlen - expected_z) < TOL, f"Scaled Z height: expected {expected_z}, got {bbF.zlen}"
    
        # Uniform scaling via bounding box ratios
        assert abs((xlen3 / xlen2) - s) < TOL, f"X scale: expected {s}, got {xlen3/xlen2}"
        assert abs((ylen3 / ylen2) - s) < TOL, f"Y scale: expected {s}, got {ylen3/ylen2}"
        assert abs((zlen3 / zlen2) - s) < TOL, f"Z scale: expected {s}, got {zlen3/zlen2}"
    
        # Scaling should preserve bbox center relative to origin (i.e., center scales by s)
        cx2 = (bb2.xmin + bb2.xmax) / 2.0
        cy2 = (bb2.ymin + bb2.ymax) / 2.0
        assert abs(cx3 - cx2 * s) < TOL, f"BB center X scaling: expected {cx2*s}, got {cx3}"
        assert abs(cy3 - cy2 * s) < TOL, f"BB center Y scaling: expected {cy2*s}, got {cy3}"
    
        # Volume scaling check: V_scaled = V * s^3
        v2 = solid2.Volume()
        v3 = solid3.Volume()
        expected_v3 = v2 * (s ** 3)
        rel_err = abs(v3 - expected_v3) / expected_v3 if expected_v3 != 0 else float("inf")
        assert rel_err < 1e-4, f"Volume scaling: expected {expected_v3}, got {v3} (rel_err={rel_err})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00681589/gpt_generated.stl')
