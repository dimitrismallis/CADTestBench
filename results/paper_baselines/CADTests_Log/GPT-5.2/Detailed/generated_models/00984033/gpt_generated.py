import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def circle_strip_area(r: float, z0: float, z1: float, zmin: float, zmax: float) -> float:
        """
        Area of intersection between a circle of radius r centered at z=z0 (in Z),
        and a horizontal strip [zmin, zmax]. (2D area in XZ plane, but with X as the circle axis.)
        Here we only care about vertical clipping in Z; circle equation x^2 + (z-z0)^2 <= r^2.
        The strip area equals integral_{z=clamp}^{clamp} 2*sqrt(r^2-(z-z0)^2) dz.
    
        Uses analytic antiderivative:
          ∫ 2*sqrt(r^2-u^2) du = u*sqrt(r^2-u^2) + r^2*asin(u/r)
        """
        # clamp strip bounds to circle vertical extent
        a = max(zmin, z0 - r)
        b = min(zmax, z0 + r)
        if b <= a:
            return 0.0
    
        def F(u: float) -> float:
            # u is (z - z0)
            # guard numeric
            t = max(0.0, r * r - u * u)
            return u * math.sqrt(t) + (r * r) * math.asin(max(-1.0, min(1.0, u / r)))
    
        ua = a - z0
        ub = b - z0
        return F(ub) - F(ua)
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as provided)
        L = 1.5
        W = 0.017559
        H = 0.546823
    
        hole_d = 0.301003
        hole_r = hole_d / 2.0
    
        # Hole positioning (relative to left and top edges)
        x_from_left = 0.446488
        z_from_top  = 0.050167
    
        extra_spacing = 0.050167
        pitch = hole_d + extra_spacing
    
        # --- Step 1: Base rectangular plate (box), centered at origin ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        solid = result.val()
        bb = solid.BoundingBox()
        print("[Step 1 - Base plate] BoundingBox (xlen, ylen, zlen): "
              f"({bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f})")
        print(f"[Step 1 - Base plate] Expected (L,W,H): ({L:.6f}, {W:.6f}, {H:.6f})")
        print(f"[Step 1 - Base plate] Volume: {solid.Volume():.9f} expected: {(L*W*H):.9f}")
        print(f"[Step 1 - Base plate] Faces: {result.faces().size()} expected: 6")
        ok_dims = (abs(bb.xlen - L) < 1e-6 and abs(bb.ylen - W) < 1e-6 and abs(bb.zlen - H) < 1e-6)
        print(f"[Step 1 - Base plate] {'PASS' if ok_dims else 'MISMATCH: base dimensions'}")
    
        # --- Step 2: Cut three circular holes through width (Y direction) ---
        x1 = -L / 2.0 + x_from_left
        z_h = +H / 2.0 - z_from_top
        pts = [(x1 + i * pitch, z_h) for i in range(3)]
    
        result = (
            result
            .faces(">Y").workplane(centerOption="CenterOfMass")
            .pushPoints(pts)
            .circle(hole_r)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        solid = result.val()
        bb = solid.BoundingBox()
        cyl_faces = result.faces("%Cylinder").size()
        solids_ct = result.solids().size()
    
        # expected removed volume based on clipped circle area inside plate in Z
        zmin = -H / 2.0
        zmax = +H / 2.0
        clipped_area = circle_strip_area(hole_r, z_h, z_h, zmin, zmax)  # (z0 used; z1 unused)
        expected_removed = 3.0 * clipped_area * W
        expected_vol = (L * W * H) - expected_removed
    
        print("[Step 2 - Holes thru width] BoundingBox (xlen, ylen, zlen): "
              f"({bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f}) (should be unchanged)")
        print(f"[Step 2 - Holes thru width] Solids count: {solids_ct} (expected: 1)")
        print(f"[Step 2 - Holes thru width] Cylindrical faces: {cyl_faces} (expected: 3)")
        print(f"[Step 2 - Holes thru width] Clipped area per hole: {clipped_area:.9f} (<= full circle {math.pi*hole_r**2:.9f})")
        print(f"[Step 2 - Holes thru width] Volume: {solid.Volume():.9f} expected ~ {expected_vol:.9f}")
        ok_step2 = (solids_ct == 1 and cyl_faces == 3 and abs(bb.xlen - L) < 1e-6)
        print(f"[Step 2 - Holes thru width] {'PASS' if ok_step2 else 'MISMATCH: solids/cylinders/dims after cut'}")
    
        # --- Step 3: Rotate final part 180 degrees around Z axis ---
        result = result.rotate((0, 0, 0), (0, 0, 1), 180)
    
        # --- Debug: Step 3 ---
        solid = result.val()
        bb = solid.BoundingBox()
        com = cq.Shape.centerOfMass(solid)
        print("[Step 3 - Rotate] BoundingBox (xlen, ylen, zlen): "
              f"({bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f}) (should be unchanged)")
        print(f"[Step 3 - Rotate] Volume: {solid.Volume():.9f}")
        print(f"[Step 3 - Rotate] Center of Mass: ({com.x:.6f}, {com.y:.6f}, {com.z:.6f})")
        print(f"[Step 3 - Rotate] {'PASS' if (abs(bb.xlen-L)<1e-6 and abs(bb.ylen-W)<1e-6 and abs(bb.zlen-H)<1e-6) else 'MISMATCH: dims after rotate'}")
    
        # --- Final object verification ---
        TOL = 1e-5
        VOL_REL_TOL = 0.03
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions unchanged
        assert abs(bb.xlen - L) < TOL, f"Overall length X: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall width Y: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall height Z: expected {H}, got {bb.zlen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Holes: 3 cylindrical faces
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 3, f"Expected 3 cylindrical faces for 3 holes, got {cyl_faces}"
    
        # Volume: use clipped area (circle partially outside plate near top)
        zmin = -H / 2.0
        zmax = +H / 2.0
        clipped_area = circle_strip_area(hole_r, z_h, z_h, zmin, zmax)
        expected_removed = 3.0 * clipped_area * W
        expected_vol = (L * W * H) - expected_removed
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < VOL_REL_TOL, (
            f"Volume mismatch: expected ~{expected_vol}, got {actual_vol}, rel_err={rel_err}"
        )
    
        # Symmetry about Y should hold (holes cut through Y, placed with y=0 on XZ face)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.y) < 1e-6, f"COM Y expected ~0, got {com.y}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00984033/gpt_generated.stl')
