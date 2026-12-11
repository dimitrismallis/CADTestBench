import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Units: treat given "units" as mm-equivalents in CadQuery (unitless).
        H = 0.75
        od = 0.078575
        id_ = 0.058318
        ro = od / 2.0
        ri = id_ / 2.0
    
        cut_d = 0.078654
        cut_r = cut_d / 2.0
    
        TOL = 1e-4
    
        # --- Step 1: Create base hollow cylinder (tube), centered on origin, axis along Z ---
        # Make an outer cylinder and subtract an inner cylinder (through all height)
        outer = cq.Workplane("XY").cylinder(H, ro)
        inner = cq.Workplane("XY").cylinder(H + 0.02 * H, ri)  # slightly longer to guarantee full cut
        result = outer.cut(inner)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        vol1 = s1.Volume()
        exp_vol1 = math.pi * (ro**2 - ri**2) * H
        print("[Step 1 - Tube] BB (x,y,z) = "
              f"({bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f}) expected approx "
              f"({od:.6f}, {od:.6f}, {H:.6f})")
        print(f"[Step 1 - Tube] Volume = {vol1:.9f}, expected = {exp_vol1:.9f}")
        print(f"[Step 1 - Tube] Faces = {result.faces().size()} (expect >=4: outer cyl, inner cyl, top annulus, bottom annulus)")
        print(f"[Step 1 - Tube] Cyl faces = {result.faces('%Cylinder').size()} (expected 2: inner+outer)")
        ok1 = (abs(bb1.xlen - od) < 5*TOL and abs(bb1.zlen - H) < 5*TOL and result.faces("%Cylinder").size() == 2)
        print(f"[Step 1 - Tube] {'PASS' if ok1 else 'MISMATCH'}")
    
        # --- Step 2: "Extrude it along its length" (interpretation: confirm/keep the axial length H) ---
        # No-op geometry-wise, but keep as a named step for clarity. (If user intended longer length, H would be increased.)
        result2 = result
    
        # --- Debug: Step 2 ---
        s2 = result2.val()
        bb2 = s2.BoundingBox()
        print("[Step 2 - Axial length confirm] BB zlen = "
              f"{bb2.zlen:.6f} expected {H:.6f}")
        print(f"[Step 2 - Axial length confirm] Volume = {s2.Volume():.9f} (unchanged expected ~{exp_vol1:.9f})")
        print(f"[Step 2 - Axial length confirm] {'PASS' if abs(bb2.zlen - H) < 5*TOL else 'MISMATCH'}")
    
        # --- Step 3: Build the semi-circular cutting solid (half-cylinder) ---
        # Create a half-disk on YZ plane, then extrude along X (length larger than tube diameter).
        cut_len = od * 2.5  # long enough to fully pass through the tube
        half_cyl = (
            cq.Workplane("YZ")
            .moveTo(0, 0)
            .radiusArc((0, cut_r), cut_r)  # quarter? safer: build semicircle with 3-point arc
        )
        # The above is fragile; instead use a robust semicircle profile:
        half_profile = (
            cq.Workplane("YZ")
            .moveTo(0, 0)
            .threePointArc((cut_r, 0), (0, cut_r))  # arc from (0,0) to (0,cut_r) via (cut_r,0)
            .lineTo(0, 0)
            .close()
        )
        # Extrude along X (normal to YZ)
        half_cyl = half_profile.extrude(cut_len, both=True)
    
        # Position cut at mid-height (z=0 already) and shift in Y so it intersects tube mid-wall.
        # We want the semicircle diameter roughly matching OD, so place its flat side tangent-ish to tube centerline:
        # Put it centered at y=0 so it removes a "bite" through the center; user asked "from the middle".
        # Add a small Y offset to avoid perfectly symmetric ambiguous cut? We'll keep at y=0.
        # Also rotate if needed: current extrude is along X already; keep orientation.
        cutter = half_cyl.translate((0, 0, 0))
    
        # --- Debug: Step 3 ---
        c3 = cutter.val()
        bb3 = c3.BoundingBox()
        print("[Step 3 - Cutter (half-cylinder)] BB (x,y,z) = "
              f"({bb3.xlen:.6f}, {bb3.ylen:.6f}, {bb3.zlen:.6f}) expected approx "
              f"(~{cut_len:.6f}, ~{cut_r:.6f}, ~{cut_r:.6f})")
        print(f"[Step 3 - Cutter (half-cylinder)] Volume = {c3.Volume():.9f}")
        print(f"[Step 3 - Cutter (half-cylinder)] Faces = {cutter.faces().size()} (expect > 0)")
        print(f"[Step 3 - Cutter (half-cylinder)] {'PASS' if bb3.xlen > cut_len*0.9 else 'MISMATCH'}")
    
        # --- Step 4: Cut the semi-circular shape from the middle of the tube ---
        result = result2.cut(cutter)
    
        # --- Debug: Step 4 ---
        s4 = result.val()
        bb4 = s4.BoundingBox()
        vol4 = s4.Volume()
        print("[Step 4 - Tube with semicircular cut] BB (x,y,z) = "
              f"({bb4.xlen:.6f}, {bb4.ylen:.6f}, {bb4.zlen:.6f}) expected zlen ~{H:.6f}, x/y near OD but may reduce due to cut")
        print(f"[Step 4 - Tube with semicircular cut] Volume = {vol4:.9f} (should be < {exp_vol1:.9f})")
        print(f"[Step 4 - Tube with semicircular cut] Faces = {result.faces().size()}, Cyl faces = {result.faces('%Cylinder').size()}")
        print(f"[Step 4 - Tube with semicircular cut] {'PASS' if vol4 < vol1 and abs(bb4.zlen - H) < 5*TOL else 'MISMATCH'}")
    
        # --- Final object verification ---
        final = result
        sf = final.val()
        bbf = sf.BoundingBox()
        volf = sf.Volume()
    
        # Overall axial length preserved
        assert abs(bbf.zlen - H) < 5*TOL, f"Z length: expected {H}, got {bbf.zlen}"
    
        # Outer diameter should not exceed original OD by more than tolerance (cut shouldn't add material)
        assert bbf.xlen <= od + 5*TOL, f"X size should be <= OD ({od}); got {bbf.xlen}"
        assert bbf.ylen <= od + 5*TOL, f"Y size should be <= OD ({od}); got {bbf.ylen}"
    
        # Must remain hollow: still has at least one inner cylindrical face (the bore)
        cyl_faces = final.faces("%Cylinder").size()
        assert cyl_faces >= 2, f"Expected at least 2 cylindrical faces (outer + inner bore), got {cyl_faces}"
    
        # Volume sanity: should be less than initial tube volume, but positive
        assert volf > 0, f"Final volume must be positive, got {volf}"
        assert volf < exp_vol1, f"Final volume must be less than tube volume {exp_vol1}, got {volf}"
    
        # The cut should have introduced additional faces (in most cases)
        assert final.faces().size() >= result2.faces().size(), (
            f"Face count after cut should be >= before cut; before {result2.faces().size()}, after {final.faces().size()}"
        )
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00520402/gpt_generated.stl')
