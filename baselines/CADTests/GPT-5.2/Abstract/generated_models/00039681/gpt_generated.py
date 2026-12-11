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
        # --- Parameters ---
        outer_d = 30.0
        total_len = 40.0
        half_len = total_len / 2.0
    
        # Two distinct inner hole diameters; smaller is 2/3 of larger
        inner_d_large = 18.0
        inner_d_small = (2.0 / 3.0) * inner_d_large  # 12.0
    
        outer_r = outer_d / 2.0
        r_small = inner_d_small / 2.0
        r_large = inner_d_large / 2.0
    
        # --- Step 1: First half pipe (smaller hole) ---
        result = (
            cq.Workplane("XY")
            .circle(outer_r)
            .circle(r_small)
            .extrude(half_len)
        )
    
        # --- Step 2: Second half pipe (larger hole) extruded from the end face of first half ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(outer_r)
            .circle(r_large)
            .extrude(half_len)
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box: OD and total length
        assert abs(bb.xlen - outer_d) < TOL, f"Overall X (OD): expected {outer_d}, got {bb.xlen}"
        assert abs(bb.ylen - outer_d) < TOL, f"Overall Y (OD): expected {outer_d}, got {bb.ylen}"
        assert abs(bb.zlen - total_len) < TOL, f"Overall Z (length): expected {total_len}, got {bb.zlen}"
    
        # Should be exactly one solid
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Determine inner radius by probing isInside along +X at a given z slice.
        # For a hollow pipe, points with r < inner_r are void (outside solid), and r > inner_r (until outer_r) are inside.
        def inner_radius_by_probe(z_mid: float) -> float:
            r_lo, r_hi = 0.0, outer_r
            for _ in range(60):
                r_mid = 0.5 * (r_lo + r_hi)
                inside = solid.isInside((r_mid, 0, z_mid), tolerance=1e-6)
                if inside:
                    r_hi = r_mid
                else:
                    r_lo = r_mid
            return r_hi
    
        z_small_mid = half_len / 2.0
        z_large_mid = half_len + half_len / 2.0
    
        inner_r_small_meas = inner_radius_by_probe(z_small_mid)
        inner_r_large_meas = inner_radius_by_probe(z_large_mid)
    
        assert abs(inner_r_small_meas - r_small) < 0.05, (
            f"Small-bore inner radius: expected {r_small}, got {inner_r_small_meas}"
        )
        assert abs(inner_r_large_meas - r_large) < 0.05, (
            f"Large-bore inner radius: expected {r_large}, got {inner_r_large_meas}"
        )
    
        # Ratio check (small is 2/3 of large)
        ratio_meas = inner_r_small_meas / inner_r_large_meas
        ratio_exp = r_small / r_large
        assert abs(ratio_meas - ratio_exp) < 0.02, (
            f"Radius ratio small/large: expected {ratio_exp}, got {ratio_meas}"
        )
    
        # Cylindrical face sanity: outer curved face + two inner bore faces => at least 3
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces >= 3, f"Cylindrical faces: expected >= 3, got {cyl_faces}"
    
        # Volume check (analytic): outer cylinder minus two inner cylinders each over half length
        vol_outer = math.pi * (outer_r ** 2) * total_len
        vol_inner = math.pi * (r_small ** 2) * half_len + math.pi * (r_large ** 2) * half_len
        expected_vol = vol_outer - vol_inner
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Center of mass: x=y=0 by axial symmetry, but z is shifted due to different bores.
        com = solid.Center()
        assert abs(com.x) < TOL, f"COM X: expected 0, got {com.x}"
        assert abs(com.y) < TOL, f"COM Y: expected 0, got {com.y}"
    
        # Expected COM-z from two half volumes located at z=half_len/2 and z=half_len+half_len/2
        area_small_half = math.pi * (outer_r**2 - r_small**2)
        area_large_half = math.pi * (outer_r**2 - r_large**2)
        vol_small_half = area_small_half * half_len
        vol_large_half = area_large_half * half_len
        z1 = half_len / 2.0
        z2 = half_len + half_len / 2.0
        expected_com_z = (vol_small_half * z1 + vol_large_half * z2) / (vol_small_half + vol_large_half)
    
        assert abs(com.z - expected_com_z) < 0.2, (
            f"COM Z: expected {expected_com_z}, got {com.z}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00039681/gpt_generated.stl')
