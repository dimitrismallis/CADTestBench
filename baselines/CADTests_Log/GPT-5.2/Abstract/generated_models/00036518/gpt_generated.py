import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def _safe_val(wp: cq.Workplane):
        return None if wp.solids().size() == 0 else wp.val()
    
    def _print_state(tag: str, wp: cq.Workplane, expected_dims=None, expected_vol=None):
        s = _safe_val(wp)
        if s is None:
            print(f"{tag} EMPTY/NO SOLID (solids=0, faces={wp.faces().size()}, edges={wp.edges().size()})")
            return
        bb = s.BoundingBox()
        vol = s.Volume()
        print(f"{tag} BoundingBox: x={bb.xlen:.3f}, y={bb.ylen:.3f}, z={bb.zlen:.3f}")
        if expected_dims:
            ex, ey, ez = expected_dims
            ok_dims = (abs(bb.xlen - ex) < 1e-3 and abs(bb.ylen - ey) < 1e-3 and abs(bb.zlen - ez) < 1e-3)
            print(f"{tag} Expected dims: x={ex:.3f}, y={ey:.3f}, z={ez:.3f} -> {'PASS' if ok_dims else 'MISMATCH'}")
        print(f"{tag} Volume: {vol:.3f}" + (f" (expected {expected_vol:.3f})" if expected_vol is not None else ""))
        print(f"{tag} Solids: {wp.solids().size()}, Faces: {wp.faces().size()}, Planar: {wp.faces('%Plane').size()}, Cyl: {wp.faces('%Cylinder').size()}")
    
    def _make_base_cyl(D: float, H: float) -> cq.Workplane:
        return cq.Workplane("XY").cylinder(H, D / 2.0)
    
    def _angled_plane(angle_deg: float) -> cq.Plane:
        ang = math.radians(angle_deg)
        normal = cq.Vector(0, math.sin(ang), math.cos(ang))  # rotate +Z toward +Y about X
        xdir = cq.Vector(1, 0, 0)
        return cq.Plane(origin=(0, 0, 0), xDir=xdir, normal=normal)
    
    def _make_one_sided_cutter(plane: cq.Plane, offset_along_normal: float, size: float, depth: float) -> cq.Workplane:
        cutter = cq.Workplane(plane).rect(size, size).extrude(depth, combine=False)
        if abs(offset_along_normal) > 1e-12:
            n = plane.zDir
            cutter = cutter.translate((n.x * offset_along_normal, n.y * offset_along_normal, n.z * offset_along_normal))
        return cutter
    
    def _cut_with_offset(D: float, H: float, angle_deg: float, offset: float) -> cq.Workplane:
        base = _make_base_cyl(D, H)
        plane = _angled_plane(angle_deg)
        size = 6.0 * D
        depth = 12.0 * D
        cutter = _make_one_sided_cutter(plane, offset_along_normal=offset, size=size, depth=depth)
        return base.cut(cutter)
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        D = 30.0
        H = 2.0 * D
        angle_deg = 35.0
    
        base = _make_base_cyl(D, H)
        expected_base_vol = math.pi * (D / 2.0) ** 2 * H
    
        # --- Debug: Step 1 - Base cylinder ---
        print(f"[Step 1 - Base cylinder] D={D:.2f}, H={H:.2f} (H=2D)")
        _print_state("[Step 1 - Base cylinder]", base, expected_dims=(D, D, H), expected_vol=expected_base_vol)
        print(f"[Step 1 - Base cylinder] PASS" if base.solids().size() == 1 else "[Step 1 - Base cylinder] MISMATCH: not exactly one solid")
    
        # --- Step 2: Search offset to remove 1/3 material ---
        target_removed_frac = 1.0 / 3.0
        target_remaining_vol = expected_base_vol * (1.0 - target_removed_frac)
    
        def remaining_volume_at(off: float) -> float:
            r = _cut_with_offset(D, H, angle_deg, off)
            s = _safe_val(r)
            return 0.0 if s is None else s.Volume()
    
        scan = [(-6*D + i*(12*D)/24) for i in range(25)]  # -6D..+6D
        vols = [(o, remaining_volume_at(o)) for o in scan]
    
        # --- Debug: Step 2 - Scan report ---
        print(f"[Step 2 - Offset search] Target remaining volume: {target_remaining_vol:.3f}")
        print("[Step 2 - Offset search] Scan (offset -> remaining volume):")
        for o, v in vols[::4]:
            print(f"  off={o:8.3f} -> Vrem={v:10.3f}")
    
        lo = hi = None
        v_lo = v_hi = None
        for (o1, v1), (o2, v2) in zip(vols[:-1], vols[1:]):
            if (v1 - target_remaining_vol) == 0:
                lo = hi = o1
                v_lo = v_hi = v1
                break
            if (v1 - target_remaining_vol) * (v2 - target_remaining_vol) < 0:
                lo, v_lo = o1, v1
                hi, v_hi = o2, v2
                break
    
        bracket_ok = lo is not None
        print(f"[Step 2 - Offset search] Bracket: {'PASS' if bracket_ok else 'MISMATCH: could not bracket target in scan range'}")
        if not bracket_ok:
            best_off = 0.0
        else:
            best_off = None
            best_err = 1e99
            for i in range(35):
                mid = 0.5 * (lo + hi)
                v_mid = remaining_volume_at(mid)
                err = abs(v_mid - target_remaining_vol)
                if err < best_err:
                    best_err = err
                    best_off = mid
    
                if i in (0, 1, 2, 5, 10, 20, 34):
                    print(f"[Step 2 - Offset search] iter={i:02d} off={mid:.6f} Vrem={v_mid:.3f} err={err:.3f}")
    
                if (v_lo - target_remaining_vol) * (v_mid - target_remaining_vol) > 0:
                    lo, v_lo = mid, v_mid
                else:
                    hi, v_hi = mid, v_mid
    
        # --- Step 3: Final model ---
        result = _cut_with_offset(D, H, angle_deg, best_off)
        s_final = result.val()
        final_vol = s_final.Volume()
        removed_frac = (expected_base_vol - final_vol) / expected_base_vol
    
        # --- Debug: Step 3 - Final cut ---
        print(f"[Step 3 - Final cut] angle={angle_deg:.2f} deg, chosen offset={best_off:.6f}")
        _print_state("[Step 3 - Final cut]", result)
        print(f"[Step 3 - Final cut] Removed fraction: {removed_frac*100:.2f}% (target 33.33%)")
        print(f"[Step 3 - Final cut] {'PASS' if abs(removed_frac - 1/3) < 0.02 else 'MISMATCH: removed fraction not within 2% abs'}")
    
        # --- Final object verification ---
        TOL = 1e-3
    
        s_base = base.val()
        bb_base = s_base.BoundingBox()
        assert abs(bb_base.xlen - D) < TOL, f"Base X size: expected {D}, got {bb_base.xlen}"
        assert abs(bb_base.ylen - D) < TOL, f"Base Y size: expected {D}, got {bb_base.ylen}"
        assert abs(bb_base.zlen - H) < TOL, f"Base Z size: expected {H}, got {bb_base.zlen}"
        assert abs(s_base.Volume() - expected_base_vol) / expected_base_vol < 1e-6, (
            f"Base volume: expected {expected_base_vol}, got {s_base.Volume()}"
        )
    
        assert result.solids().size() == 1, f"Final result should contain 1 solid, got {result.solids().size()}"
        s_final = result.val()
        bb_final = s_final.BoundingBox()
    
        # Extents should not exceed original extents
        assert bb_final.xlen <= bb_base.xlen + 1e-6, f"Final X extent grew: base {bb_base.xlen}, final {bb_final.xlen}"
        assert bb_final.ylen <= bb_base.ylen + 1e-6, f"Final Y extent grew: base {bb_base.ylen}, final {bb_final.ylen}"
        assert bb_final.zlen <= bb_base.zlen + 1e-6, f"Final Z extent grew: base {bb_base.zlen}, final {bb_final.zlen}"
    
        # Remove ~1/3
        removed_frac_final = (s_base.Volume() - s_final.Volume()) / s_base.Volume()
        assert abs(removed_frac_final - (1.0 / 3.0)) < 0.02, (
            f"Removed fraction: expected ~{1/3:.6f}, got {removed_frac_final:.6f} "
            f"(remaining vol {s_final.Volume():.3f} of base {s_base.Volume():.3f})"
        )
    
        # Geometry sanity
        assert result.faces("%Cylinder").size() >= 1, f"Cylindrical faces: expected >=1, got {result.faces('%Cylinder').size()}"
    
        # Planar faces: could be 2 (one end cap removed completely, plus the angled cut face)
        planar_cnt = result.faces("%Plane").size()
        assert planar_cnt >= 2, f"Planar faces: expected >=2, got {planar_cnt}"
    
        # Ensure there is an "angled" planar face (not parallel to XY). Faces("|Z") are planar faces parallel to XY.
        angled_planar_cnt = result.faces("%Plane").faces("not(|Z)").size()
        assert angled_planar_cnt >= 1, f"Expected at least 1 angled planar face (not parallel to XY), got {angled_planar_cnt}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00036518/gpt_generated.stl')
