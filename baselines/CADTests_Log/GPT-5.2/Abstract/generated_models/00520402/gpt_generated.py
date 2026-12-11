import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def _report(step_name: str, wp: cq.Workplane, expected_dims=None):
        shape = wp.val()
        bb = shape.BoundingBox()
        vol = shape.Volume()
        faces = wp.faces().size()
        edges = wp.edges().size()
        solids = wp.solids().size()
        cyl_faces = wp.faces("%Cylinder").size()
        plane_faces = wp.faces("%Plane").size()
    
        print(f"[{step_name}] Solids: {solids}")
        print(f"[{step_name}] BoundingBox (mm): x={bb.xlen:.3f}, y={bb.ylen:.3f}, z={bb.zlen:.3f}")
        if expected_dims is not None:
            ex, ey, ez = expected_dims
            ok = (abs(bb.xlen-ex) < 1e-2) and (abs(bb.ylen-ey) < 1e-2) and (abs(bb.zlen-ez) < 1e-2)
            print(f"[{step_name}] Expected dims (mm): x={ex:.3f}, y={ey:.3f}, z={ez:.3f}")
            print(f"[{step_name}] {'PASS' if ok else 'MISMATCH: bounding box dims differ'}")
        print(f"[{step_name}] Volume (mm^3): {vol:.3f}")
        print(f"[{step_name}] Faces: {faces}, Edges: {edges}, CylFaces: {cyl_faces}, PlaneFaces: {plane_faces}")
    
    def create_cad() -> cq.Workplane:
        # -------------------------
        # Parameters (mm)
        # -------------------------
        L = 120.0
        ro = 15.0
        ri = 12.0
    
        sleeve_h = 8.0
        sleeve_ro = 17.0
    
        # overlap epsilon to ensure boolean fuse (avoid just-touching faces)
        eps = 0.10
    
        # Semi-circular cut tool
        cut_r = 10.0
        cut_len = 2 * (sleeve_ro + 10.0)
        cut_y_offset = 0.0
    
        # -------------------------
        # Step 1: Long hollow cylinder (tube) by extruding an annulus
        # -------------------------
        tube = cq.Workplane("XY").circle(ro).circle(ri).extrude(L)
    
        # --- Debug: Step 1 ---
        _report("Step 1 - Hollow cylinder (tube)", tube, expected_dims=(2 * ro, 2 * ro, L))
        expected_v1 = math.pi * (ro * ro - ri * ri) * L
        print(f"[Step 1 - Hollow cylinder (tube)] Expected volume (mm^3): {expected_v1:.3f}")
        print(
            f"[Step 1 - Hollow cylinder (tube)] "
            f"{'PASS' if abs(tube.val().Volume() - expected_v1) / expected_v1 < 1e-3 else 'MISMATCH: volume differs'}"
        )
    
        # -------------------------
        # Step 2: Extrude sleeve ring on top, but overlap slightly so union produces 1 solid
        # -------------------------
        sleeve = (
            cq.Workplane("XY", origin=(0, 0, L - eps))
            .circle(sleeve_ro)
            .circle(ro)
            .extrude(sleeve_h + eps)
        )
    
        with_sleeve = tube.union(sleeve)
    
        # --- Debug: Step 2 ---
        _report(
            "Step 2 - Added top sleeve (overlapped + unioned)",
            with_sleeve,
            expected_dims=(2 * sleeve_ro, 2 * sleeve_ro, L + sleeve_h),
        )
        # expected union volume: v1 + sleeve ring vol - small overlap ring vol
        sleeve_ring_vol = math.pi * (sleeve_ro**2 - ro**2) * (sleeve_h + eps)
        overlap_ring_vol = math.pi * (sleeve_ro**2 - ro**2) * eps
        expected_v2 = expected_v1 + sleeve_ring_vol - overlap_ring_vol
        print(f"[Step 2 - Added top sleeve (overlapped + unioned)] Expected volume (mm^3): {expected_v2:.3f}")
        print(
            f"[Step 2 - Added top sleeve (overlapped + unioned)] "
            f"{'PASS' if abs(with_sleeve.val().Volume() - expected_v2) / expected_v2 < 5e-3 else 'MISMATCH: volume differs'}"
        )
    
        # -------------------------
        # Step 3: Semi-circular cut at mid-length (subtract half-cylinder tool)
        # -------------------------
        semi_tool = (
            cq.Workplane("YZ")
            .moveTo(-cut_r, 0)
            .threePointArc((0, cut_r), (cut_r, 0))
            .lineTo(-cut_r, 0)
            .close()
            .extrude(cut_len, both=True)
            .translate((0, cut_y_offset, L / 2.0))
        )
    
        result = with_sleeve.cut(semi_tool)
    
        # --- Debug: Step 3 ---
        _report(
            "Step 3 - Semi-circular cut at mid-length",
            result,
            expected_dims=(2 * sleeve_ro, 2 * sleeve_ro, L + sleeve_h),
        )
        print(
            f"[Step 3 - Semi-circular cut at mid-length] Cylindrical faces count: {result.faces('%Cylinder').size()}"
        )
    
        # -------------------------
        # --- Final object verification ---
        # -------------------------
        TOL = 1e-2
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert abs(bb.xlen - 2 * sleeve_ro) < TOL, f"X size: expected {2*sleeve_ro}, got {bb.xlen}"
        assert abs(bb.ylen - 2 * sleeve_ro) < TOL, f"Y size: expected {2*sleeve_ro}, got {bb.ylen}"
        assert abs(bb.zlen - (L + sleeve_h)) < TOL, f"Z size: expected {L+sleeve_h}, got {bb.zlen}"
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        v_step2 = with_sleeve.val().Volume()
        v_final = solid.Volume()
        assert v_final < v_step2, f"Volume: expected final < step2; got final={v_final}, step2={v_step2}"
        assert v_final > 0.5 * expected_v2, (
            f"Volume: expected not overly cut (final > 50% of step2). "
            f"got final={v_final}, step2_expected={expected_v2}"
        )
    
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 4, f"Cylindrical faces: expected >= 4, got {cyl_faces}"
    
        hit_faces = solid.facesIntersectedByLine(point=(sleeve_ro + 30, 0, L / 2.0), axis=(-1, 0, 0))
        assert len(hit_faces) >= 2, f"Ray test: expected >=2 intersected faces, got {len(hit_faces)}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00520402/gpt_generated.stl')
