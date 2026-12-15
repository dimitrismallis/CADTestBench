import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def _safe_bbox_and_volume(wp: cq.Workplane):
        """Return (has_shape, bb, vol) without throwing on empty results."""
        try:
            if wp.size() < 1:
                return False, None, None
            v = wp.val()
            bb = v.BoundingBox()
            vol = v.Volume()
            return True, bb, vol
        except Exception:
            return False, None, None
    
    
    def _print_state(tag: str, wp: cq.Workplane, expected=None):
        # Basic selection counts that should never throw
        sz = wp.size()
        face_count = wp.faces().size()
        cyl_faces = wp.faces("%Cylinder").size()
        pln_faces = wp.faces("%Plane").size()
        sol_count = wp.solids().size()
    
        print(f"[{tag}] Workplane stack size={sz}, solids_selected={sol_count}")
        print(f"[{tag}] Faces total={face_count}, planar={pln_faces}, cylindrical={cyl_faces}")
    
        has_shape, bb, vol = _safe_bbox_and_volume(wp)
        if has_shape:
            print(f"[{tag}] BB: xlen={bb.xlen:.6f}, ylen={bb.ylen:.6f}, zlen={bb.zlen:.6f}")
            print(
                f"[{tag}] BB mins/maxs: xmin={bb.xmin:.6f}, xmax={bb.xmax:.6f}, "
                f"ymin={bb.ymin:.6f}, ymax={bb.ymax:.6f}, zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f}"
            )
            print(f"[{tag}] Volume={vol:.9f}")
        else:
            print(f"[{tag}] BB/Volume: UNAVAILABLE (empty or invalid shape)")
    
        if expected and has_shape:
            checks = []
            tol = expected.get("tol", 1e-4)
            if "xlen" in expected:
                checks.append(abs(bb.xlen - expected["xlen"]) < tol)
            if "ylen" in expected:
                checks.append(abs(bb.ylen - expected["ylen"]) < tol)
            if "zlen" in expected:
                checks.append(abs(bb.zlen - expected["zlen"]) < tol)
            if "zmin" in expected:
                checks.append(abs(bb.zmin - expected["zmin"]) < tol)
            if "volume_min" in expected:
                checks.append(vol >= expected["volume_min"])
            if "volume_max" in expected:
                checks.append(vol <= expected["volume_max"])
            if "faces_min" in expected:
                checks.append(face_count >= expected["faces_min"])
            if "cyl_faces_min" in expected:
                checks.append(cyl_faces >= expected["cyl_faces_min"])
            if "planar_faces_min" in expected:
                checks.append(pln_faces >= expected["planar_faces_min"])
            ok = all(checks) if checks else True
            print(f"[{tag}] {'PASS' if ok else 'MISMATCH'} vs expected={expected}")
        elif expected and not has_shape:
            print(f"[{tag}] MISMATCH vs expected={expected} (shape empty/invalid)")
    
    
    def create_cad() -> cq.Workplane:
        D = 0.375
        R = D / 2.0
        H = 0.691189
        top_run = 0.208765
    
        # --- Step 1: Cylinder ---
        cyl = cq.Workplane("XY").circle(R).extrude(H)
    
        full_vol = math.pi * (R ** 2) * H
        _print_state(
            "Step 1 - Base cylinder",
            cyl,
            expected={
                "xlen": D, "ylen": D, "zlen": H, "zmin": 0.0,
                "volume_min": full_vol * 0.999, "volume_max": full_vol * 1.001,
                "cyl_faces_min": 1, "planar_faces_min": 2,
                "tol": 1e-4,
            },
        )
    
        # --- Step 2: Cutting solid (finite slanted box via loft between rectangles) ---
        # Use a cutter that is:
        # - long in X (covers cylinder)
        # - only moderately thick in Y (so it can't swallow everything)
        # - slanted by shifting the top rectangle in +Y by top_run
        bigX = 6 * D
        thickY = 1.10 * D  # finite thickness
        cut_solid = (
            cq.Workplane("XY")
            .rect(bigX, thickY)
            .workplane(offset=H)
            .center(0, top_run)
            .rect(bigX, thickY)
            .loft(combine=True)
        )
    
        # Position the cutter so it intersects the +Y side of the cylinder
        # (shift it upward so the lower edge of the cutter cuts off a chunk).
        y_shift = R * 0.80
        cut_solid = cut_solid.translate((0, y_shift, 0))
    
        _print_state(
            "Step 2 - Cutting solid (finite slanted cutter)",
            cut_solid,
            expected={"faces_min": 6, "planar_faces_min": 3, "tol": 1e-4},
        )
    
        # --- Step 3: Cut cylinder ---
        sliced = cyl.cut(cut_solid)
    
        _print_state(
            "Step 3 - Sliced cylinder (after cut)",
            sliced,
            expected={
                "zlen": H,
                "zmin": 0.0,
                "volume_min": full_vol * 0.45,
                "volume_max": full_vol * 0.90,
                "cyl_faces_min": 1,
                "planar_faces_min": 3,
                "tol": 5e-3,
            },
        )
    
        # --- Step 4: Orientation/positioning ---
        # Ensure base at Z=0 even if tiny numerical drift
        has_shape, bb, _ = _safe_bbox_and_volume(sliced)
        if has_shape:
            result = sliced.translate((0, 0, -bb.zmin))
        else:
            # propagate empty result (assertions will fail with clear message)
            result = sliced
    
        _print_state(
            "Step 4 - Final orientation",
            result,
            expected={"zlen": H, "zmin": 0.0, "cyl_faces_min": 1, "planar_faces_min": 3, "tol": 5e-3},
        )
    
        # --- Final object verification ---
        assert result.size() >= 1, "Result is empty (no shape on stack) after slicing"
        s = result.val()
        bb = s.BoundingBox()
        vol = s.Volume()
    
        # Height preserved
        assert abs(bb.zlen - H) < 5e-3, f"Height: expected ~{H}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < 5e-3, f"Base Z: expected ~0, got {bb.zmin}"
    
        # Cylinder should not exceed original diameter
        assert bb.xlen <= D + 5e-3, f"X size: expected <= {D}, got {bb.xlen}"
        assert bb.ylen <= D + 5e-3, f"Y size: expected <= {D}, got {bb.ylen}"
    
        # Still has cylindrical side + added cut face(s)
        cyl_count = result.faces("%Cylinder").size()
        pln_count = result.faces("%Plane").size()
        assert cyl_count >= 1, f"Cylindrical faces: expected >=1, got {cyl_count}"
        assert pln_count >= 3, f"Planar faces: expected >=3 (top,bottom,cut), got {pln_count}"
    
        # Volume fraction ~2/3 (wide tolerance)
        full_vol = math.pi * (R ** 2) * H
        frac = vol / full_vol
        assert 0.50 <= frac <= 0.85, f"Volume fraction: expected ~0.67 (0.50..0.85), got {frac:.4f}"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00036518/gpt_generated.stl')
