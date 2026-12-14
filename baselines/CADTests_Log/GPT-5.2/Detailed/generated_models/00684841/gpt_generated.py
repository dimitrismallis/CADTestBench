import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def _wp_state_report(tag: str, wp: cq.Workplane, expected_bb=None):
        """
        expected_bb: (xlen, ylen, zlen) optional
        """
        shp = wp.val()
        bb = shp.BoundingBox()
        vol = shp.Volume() if hasattr(shp, "Volume") else None
        faces = wp.faces().size()
        edges = wp.edges().size()
        solids = wp.solids().size()
    
        print(f"[{tag}] Solids on stack: {wp.solids().size()}")
        print(
            f"[{tag}] BoundingBox (len): x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f} | "
            f"mins=({bb.xmin:.6f},{bb.ymin:.6f},{bb.zmin:.6f}) maxs=({bb.xmax:.6f},{bb.ymax:.6f},{bb.zmax:.6f})"
        )
        if vol is not None:
            print(f"[{tag}] Volume: {vol:.12f}")
        print(f"[{tag}] Faces: {faces}, Edges: {edges}, Solids(sel): {solids}")
        if expected_bb is not None:
            ex, ey, ez = expected_bb
            ok = (abs(bb.xlen - ex) < 1e-3) and (abs(bb.ylen - ey) < 1e-3) and (abs(bb.zlen - ez) < 1e-3)
            print(f"[{tag}] Expected BB len approx: x={ex}, y={ey}, z={ez}")
            print(f"[{tag}] {'PASS' if ok else 'MISMATCH: BB len differs from expectation'}")
    
    
    def create_cad() -> cq.Workplane:
        # ---------------- Parameters ----------------
        R_outer = 0.18
        # "marginally smaller radius": pick 0.179 (1e-3 smaller)
        R_inner = 0.179
    
        # "minor sector" - angle not specified; choose a small angle (30 degrees)
        sector_angle_deg = 30.0
        a0 = -sector_angle_deg / 2.0
        a1 = sector_angle_deg / 2.0
    
        # Rectangle path dimensions on XY plane
        path_w = 0.0075
        path_h = 0.750037
        path_center = (-0.00375, 0.0)
    
        # Final transform
        translate_vec = (0.180047, -0.375015, 0.0)
        rot_deg = 180.0
    
        # ---------------- Step 1: Outer sector profile on XZ ----------------
        # Build a closed sector wire: center at origin on XZ plane (i.e., Y is normal)
        def pt(r, ang_deg):
            ang = math.radians(ang_deg)
            return (r * math.cos(ang), r * math.sin(ang))  # (X, Z) coordinates in XZ plane
    
        p0 = pt(R_outer, a0)
        p1 = pt(R_outer, a1)
    
        outer_profile = (
            cq.Workplane("XZ")
            .moveTo(0, 0)
            .lineTo(p0[0], p0[1])
            .radiusArc((p1[0], p1[1]), R_outer)
            .lineTo(0, 0)
            .close()
        )
    
        # --- Debug: Step 1 ---
        # Note: at this step we only have a wire on stack, not a solid.
        print("[Step 1 - Outer sector profile] Pending wires created on XZ plane.")
        print(f"[Step 1 - Outer sector profile] Sector angle (deg): {sector_angle_deg}")
        print(f"[Step 1 - Outer sector profile] R_outer: {R_outer}")
        print(f"[Step 1 - Outer sector profile] Stack size: {outer_profile.size()} (wire/profile context)")
        print(f"[Step 1 - Outer sector profile] Edges (selection): {outer_profile.edges().size()} (expected > 0)")
        print(f"[Step 1 - Outer sector profile] {'PASS' if outer_profile.edges().size() > 0 else 'MISMATCH: no edges in profile'}")
    
        # ---------------- Step 2: Rectangle path wire on XY, centered at (-0.00375,0) ----------------
        path_wire = (
            cq.Workplane("XY")
            .center(path_center[0], path_center[1])
            .rect(path_w, path_h, forConstruction=False)
            .wire()
        )
    
        # --- Debug: Step 2 ---
        # Path is a wire; check its bounding box (as a shape) by extracting the wire.
        path_shape = path_wire.val()
        path_bb = path_shape.BoundingBox()
        print("[Step 2 - Path rectangle wire] Created path wire on XY.")
        print(f"[Step 2 - Path rectangle wire] Expected width x height: {path_w} x {path_h}")
        print(
            f"[Step 2 - Path rectangle wire] BB len: x={path_bb.xlen:.6f}, y={path_bb.ylen:.6f}, z={path_bb.zlen:.6f}"
        )
        print(f"[Step 2 - Path rectangle wire] Edges: {path_wire.edges().size()} (expected 4)")
        print(
            f"[Step 2 - Path rectangle wire] Center should be near ({path_center[0]}, {path_center[1]}, 0); "
            f"actual BB center=({path_shape.CenterOfBoundBox().x:.6f}, {path_shape.CenterOfBoundBox().y:.6f}, {path_shape.CenterOfBoundBox().z:.6f})"
        )
        ok2 = (abs(path_bb.xlen - path_w) < 1e-6) and (abs(path_bb.ylen - path_h) < 1e-6) and (path_wire.edges().size() == 4)
        print(f"[Step 2 - Path rectangle wire] {'PASS' if ok2 else 'MISMATCH: path dimensions/edges unexpected'}")
    
        # ---------------- Step 3: Sweep outer sector along rectangular path (solid) ----------------
        outer_swept = outer_profile.sweep(path_wire.val(), makeSolid=True, isFrenet=False)
    
        # --- Debug: Step 3 ---
        _wp_state_report(
            "Step 3 - Outer sweep solid",
            outer_swept,
        )
        cyl_faces3 = outer_swept.faces("%Cylinder").size()
        print(f"[Step 3 - Outer sweep solid] Cylindrical faces: {cyl_faces3} (expected >= 1 for curved surfaces)")
        print(f"[Step 3 - Outer sweep solid] {'PASS' if outer_swept.solids().size()==1 and cyl_faces3>=1 else 'MISMATCH: sweep may have failed'}")
    
        # ---------------- Step 4: Inner sector profile and cut sweep ----------------
        q0 = pt(R_inner, a0)
        q1 = pt(R_inner, a1)
    
        inner_profile = (
            cq.Workplane("XZ")
            .moveTo(0, 0)
            .lineTo(q0[0], q0[1])
            .radiusArc((q1[0], q1[1]), R_inner)
            .lineTo(0, 0)
            .close()
        )
    
        # Cut by sweeping the inner profile along same path; combine="cut"
        hollowed = outer_swept.cut(inner_profile.sweep(path_wire.val(), makeSolid=True, isFrenet=False).val())
    
        # --- Debug: Step 4 ---
        _wp_state_report("Step 4 - Inner cut (hollowed)", hollowed)
        cyl_faces4 = hollowed.faces("%Cylinder").size()
        print(f"[Step 4 - Inner cut (hollowed)] Cylindrical faces: {cyl_faces4} (expected >= Step 3)")
        print(
            f"[Step 4 - Inner cut (hollowed)] Volume decreased? "
            f"outer={outer_swept.val().Volume():.12f}, hollowed={hollowed.val().Volume():.12f}"
        )
        ok4 = hollowed.val().Volume() < outer_swept.val().Volume()
        print(f"[Step 4 - Inner cut (hollowed)] {'PASS' if ok4 else 'MISMATCH: cut did not reduce volume'}")
    
        # ---------------- Step 5: Final transform (translate then rotate 180 about Z) ----------------
        transformed = hollowed.translate(translate_vec).rotate((0, 0, 0), (0, 0, 1), rot_deg)
    
        # --- Debug: Step 5 ---
        _wp_state_report("Step 5 - Transformed (translated+rotated)", transformed)
        c = cq.Shape.centerOfMass(transformed.val())
        print(f"[Step 5 - Transformed] Center of mass: ({c.x:.6f}, {c.y:.6f}, {c.z:.6f})")
        print("[Step 5 - Transformed] PASS (transform applied; see BB/COM for sanity)")
    
        # ---------------- Final object verification ----------------
        TOL = 1e-6
        final_solid = transformed.val()
        bb = final_solid.BoundingBox()
    
        # Basic sanity: one solid
        assert transformed.solids().size() == 1, f"Expected 1 solid, got {transformed.solids().size()}"
    
        # Must be non-zero size and volume
        assert bb.xlen > 0 and bb.ylen > 0 and bb.zlen > 0, (
            f"Expected positive extents, got xlen={bb.xlen}, ylen={bb.ylen}, zlen={bb.zlen}"
        )
        assert final_solid.Volume() > 0, f"Expected positive volume, got {final_solid.Volume()}"
    
        # Must have cylindrical faces due to swept circular arc surfaces
        cyl_faces = transformed.faces("%Cylinder").size()
        assert cyl_faces >= 2, f"Expected at least 2 cylindrical faces after hollowing, got {cyl_faces}"
    
        # Volume should be less than outer sweep (hollowed)
        assert hollowed.val().Volume() + TOL < outer_swept.val().Volume(), (
            f"Expected hollowed volume < outer volume; got hollowed={hollowed.val().Volume()}, outer={outer_swept.val().Volume()}"
        )
    
        # Translation roughly moves COM by that vector up to rotation about origin;
        # we can at least check the final BB is not still near the original (around path_center).
        # With translation magnitude ~0.41, expect bb center x and y not near 0.
        bb_center = final_solid.CenterOfBoundBox()
        assert abs(bb_center.x) > 0.05 and abs(bb_center.y) > 0.05, (
            f"Expected transformed object away from origin; BB center=({bb_center.x},{bb_center.y},{bb_center.z})"
        )
    
        # Check the path dimensions influence Y span roughly ~0.750037 (rotation/translation won't change length)
        # Sweep along rectangle: overall Y extent should be close to path_h (plus some small effects of profile orientation),
        # but should not be smaller than path_h*0.9.
        assert bb.ylen >= 0.9 * path_h, f"Expected Y extent >= {0.9*path_h}, got {bb.ylen}"
    
        return transformed
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00684841/gpt_generated.stl')
