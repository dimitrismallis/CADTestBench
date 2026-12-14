import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def _regular_polygon_points(n, radius, rot_deg=0.0):
        """Return list of (x,y) points for a regular n-gon with circumradius=radius."""
        pts = []
        rot = math.radians(rot_deg)
        for k in range(n):
            ang = rot + 2.0 * math.pi * k / n
            pts.append((radius * math.cos(ang), radius * math.sin(ang)))
        return pts
    
    
    def _hex_circumradius_from_side(side_len: float) -> float:
        # For a regular hexagon: circumradius R == side length s
        return side_len
    
    
    def _triangle_side_from_circumradius(R: float) -> float:
        # Equilateral triangle: R = a / sqrt(3)  => a = R * sqrt(3)
        return R * math.sqrt(3.0)
    
    
    def _triangle_area_from_circumradius(R: float) -> float:
        # Equilateral triangle area: A = (sqrt(3)/4)*a^2, with a = R*sqrt(3) => A = (3*sqrt(3)/4)*R^2
        return (3.0 * math.sqrt(3.0) / 4.0) * (R ** 2)
    
    
    def create_cad() -> cq.Workplane:
        # ---------------- Parameters ----------------
        s1 = 1.15342
        h1 = 0.249723
    
        s2 = 0.865066
        h2 = 0.199778
    
        s3 = 0.576711
        h3 = 0.099889
    
        tri_R_eff = 0.228054  # interpreted as circumradius ("effective radius")
        h4 = 0.079911
    
        # Rotations to avoid vertex alignment between tiers
        a1 = 0.0
        a2 = 7.0
        a3 = 19.0
        a4 = 33.0
    
        # Derived circumradii (hex: R = side)
        R1 = _hex_circumradius_from_side(s1)
        R2 = _hex_circumradius_from_side(s2)
        R3 = _hex_circumradius_from_side(s3)
    
        # ---------------- Step 1: Base hexagon ----------------
        hex1_pts = _regular_polygon_points(6, R1, rot_deg=a1)
        result = cq.Workplane("XY").polyline(hex1_pts).close().extrude(h1)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_area_hex1 = (3.0 * math.sqrt(3.0) / 2.0) * (s1 ** 2)
        expected_vol1 = expected_area_hex1 * h1
        print("[Step 1 - Hex1] bbox (x,y,z) = "
              f"({bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f})  expected z={h1:.6f}")
        print(f"[Step 1 - Hex1] volume = {vol:.9f}  expected ~{expected_vol1:.9f}")
        print(f"[Step 1 - Hex1] faces = {result.faces().size()} (expected 8 for an extruded hex prism: 6 sides + top + bottom)")
        print("[Step 1 - Hex1] "
              f"{'PASS' if abs(bb.zlen - h1) < 1e-6 and abs(vol-expected_vol1)/expected_vol1 < 1e-3 else 'MISMATCH'}")
    
        # ---------------- Step 2: Second (smaller) hexagon on top ----------------
        hex2_pts = _regular_polygon_points(6, R2, rot_deg=a2)
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .polyline(hex2_pts).close()
            .extrude(h2)
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_area_hex2 = (3.0 * math.sqrt(3.0) / 2.0) * (s2 ** 2)
        expected_vol2 = expected_area_hex2 * h2
        expected_vol12 = expected_vol1 + expected_vol2
        print("[Step 2 - Hex2] bbox (x,y,z) = "
              f"({bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f})  expected z={(h1+h2):.6f}")
        print(f"[Step 2 - Hex2] volume = {vol:.9f}  expected ~{expected_vol12:.9f}")
        print(f"[Step 2 - Hex2] faces = {result.faces().size()} (expected 14: +6 side faces + new top; old top becomes internal)")
        print("[Step 2 - Hex2] "
              f"{'PASS' if abs(bb.zlen-(h1+h2)) < 1e-6 and abs(vol-expected_vol12)/expected_vol12 < 1e-3 else 'MISMATCH'}")
    
        # ---------------- Step 3: Third (even smaller) hexagon on top ----------------
        hex3_pts = _regular_polygon_points(6, R3, rot_deg=a3)
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .polyline(hex3_pts).close()
            .extrude(h3)
        )
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_area_hex3 = (3.0 * math.sqrt(3.0) / 2.0) * (s3 ** 2)
        expected_vol3 = expected_area_hex3 * h3
        expected_vol123 = expected_vol12 + expected_vol3
        print("[Step 3 - Hex3] bbox (x,y,z) = "
              f"({bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f})  expected z={(h1+h2+h3):.6f}")
        print(f"[Step 3 - Hex3] volume = {vol:.9f}  expected ~{expected_vol123:.9f}")
        print(f"[Step 3 - Hex3] faces = {result.faces().size()} (expected 20)")
        print("[Step 3 - Hex3] "
              f"{'PASS' if abs(bb.zlen-(h1+h2+h3)) < 1e-6 and abs(vol-expected_vol123)/expected_vol123 < 1e-3 else 'MISMATCH'}")
    
        # ---------------- Step 4: Triangle on top ----------------
        tri_pts = _regular_polygon_points(3, tri_R_eff, rot_deg=a4)
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .polyline(tri_pts).close()
            .extrude(h4)
        )
    
        # --- Debug: Step 4 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_area_tri = _triangle_area_from_circumradius(tri_R_eff)
        expected_vol4 = expected_area_tri * h4
        expected_total_vol = expected_vol123 + expected_vol4
        total_h = h1 + h2 + h3 + h4
        print("[Step 4 - Triangle] bbox (x,y,z) = "
              f"({bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f})  expected z={total_h:.6f}")
        print(f"[Step 4 - Triangle] volume = {vol:.9f}  expected ~{expected_total_vol:.9f}")
        print(f"[Step 4 - Triangle] faces = {result.faces().size()} (expected 24: +4 faces (3 sides + top))")
        tri_side = _triangle_side_from_circumradius(tri_R_eff)
        print(f"[Step 4 - Triangle] derived triangle side a = {tri_side:.6f} from R={tri_R_eff:.6f}")
        print("[Step 4 - Triangle] "
              f"{'PASS' if abs(bb.zlen-total_h) < 1e-6 and abs(vol-expected_total_vol)/expected_total_vol < 2e-3 else 'MISMATCH'}")
    
        # ---------------- Final object verification ----------------
        TOL = 1e-5
        solid = result.val()
        bb = solid.BoundingBox()
    
        total_h = h1 + h2 + h3 + h4
        expected_area_hex1 = (3.0 * math.sqrt(3.0) / 2.0) * (s1 ** 2)
        expected_area_hex2 = (3.0 * math.sqrt(3.0) / 2.0) * (s2 ** 2)
        expected_area_hex3 = (3.0 * math.sqrt(3.0) / 2.0) * (s3 ** 2)
        expected_area_tri = _triangle_area_from_circumradius(tri_R_eff)
        expected_total_vol = (
            expected_area_hex1 * h1
            + expected_area_hex2 * h2
            + expected_area_hex3 * h3
            + expected_area_tri * h4
        )
    
        # Height
        assert abs(bb.zlen - total_h) < TOL, f"Overall height: expected {total_h}, got {bb.zlen}"
    
        # Single fused solid
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # No cylindrical faces expected anywhere (only planar faces)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Expected 0 cylindrical faces, got {cyl_faces}"
    
        # Volume close to analytic sum (should be extremely close; allow tiny tolerance for kernel)
        v = solid.Volume()
        rel_err = abs(v - expected_total_vol) / expected_total_vol
        assert rel_err < 5e-3, f"Volume: expected ~{expected_total_vol}, got {v} (rel err {rel_err})"
    
        # XY extents should be driven by largest hex (circumradius = s1).
        # For a hex rotated by 0°, its bounding box should have:
        # xlen = 2R, ylen = 2R*sin(60)=sqrt(3)R. With other rotations and added smaller tiers,
        # overall x/y should still be <= 2R1 and <= 2R1, but at least near ~sqrt(3)*R1 in one axis.
        R1 = s1
        assert bb.xlen <= 2 * R1 + 1e-3, f"X extent too large: expected <= {2*R1}, got {bb.xlen}"
        assert bb.ylen <= 2 * R1 + 1e-3, f"Y extent too large: expected <= {2*R1}, got {bb.ylen}"
        assert bb.xlen >= math.sqrt(3) * R1 - 1e-3 or bb.ylen >= math.sqrt(3) * R1 - 1e-3, (
            f"Expected at least one axis near hex flat-to-flat ~{math.sqrt(3)*R1}, got xlen={bb.xlen}, ylen={bb.ylen}"
        )
    
        # Ensure the top is at +total_h (starting from z=0 extrusion)
        assert abs(bb.zmax - total_h) < TOL, f"Top Z: expected {total_h}, got {bb.zmax}"
        assert abs(bb.zmin - 0.0) < TOL, f"Bottom Z: expected 0, got {bb.zmin}"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00853706/gpt_generated.stl')
