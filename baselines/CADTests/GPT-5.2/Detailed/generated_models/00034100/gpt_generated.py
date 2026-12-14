import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given) ---
        L = 0.47368
        W = 0.31579
        H = 0.75
    
        hole_d = 0.196206
        hole_r = hole_d / 2.0
        hole_top_below_top = 0.146132
        hole_depth = H - hole_top_below_top  # from hole-start plane to bottom
    
        slit_w = 0.007895
        slit_depth = 0.196132  # from top surface downward
    
        slit_len = W / 2.0
        slit_len_fudge = slit_len + 1e-3
    
        # --- Step 1: Base block ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Step 2: Hole (starts below top surface, then cuts down to bottom) ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass", offset=-hole_top_below_top)
            .circle(hole_r)
            .cutBlind(-hole_depth)
        )
    
        # --- Step 3: Slit (top surface down to slit_depth), from hole toward +Y edge ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, slit_len_fudge / 2.0)
            .rect(slit_w, slit_len_fudge, centered=True)
            .cutBlind(-slit_depth)
        )
    
        # --- Final object verification ---
        TOL = 1e-4
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Hole should not open to top surface at center
        assert solid.isInside((0, 0, bb.zmax - 1e-4), tolerance=1e-7), (
            "Top surface at center: expected solid (hole starts below top), got void"
        )
        hole_start_z = bb.zmax - hole_top_below_top
        assert (not solid.isInside((0, 0, hole_start_z - 1e-4), tolerance=1e-7)), (
            f"Hole start: expected void just below start at z={hole_start_z - 1e-4}"
        )
        assert (not solid.isInside((0, 0, bb.zmin + 1e-4), tolerance=1e-7)), (
            "Near bottom at center: expected void (hole reaches bottom), got solid"
        )
    
        # Slit assertions at a point within slit but outside hole radius
        y_slit = min(W/2.0 - 0.01, hole_r + 0.02)
        assert y_slit > hole_r + 1e-3, f"Test setup: y_slit={y_slit} must be outside hole radius {hole_r}"
        z_top = bb.zmax - 1e-4
        z_below_slit = bb.zmax - slit_depth - 1e-4
        assert (not solid.isInside((0, y_slit, z_top), tolerance=1e-7)), (
            f"Slit: expected void near top at y={y_slit}, got solid"
        )
        assert solid.isInside((0, y_slit, z_below_slit), tolerance=1e-7), (
            f"Slit: expected solid just below slit depth at y={y_slit}, z={z_below_slit}, got void"
        )
    
        # Slit only toward +Y: point at -y_slit near top should be solid (also outside hole)
        assert solid.isInside((0, -y_slit, z_top), tolerance=1e-7), (
            f"Slit position: expected solid near top at y={-y_slit}, got void"
        )
    
        # Volume check with overlap between hole and slit
        base_vol = L * W * H
        hole_vol = math.pi * (hole_r ** 2) * hole_depth
        slit_vol = slit_w * slit_len_fudge * slit_depth
    
        overlap_depth = max(0.0, slit_depth - hole_top_below_top)
        if overlap_depth <= 0:
            overlap_vol = 0.0
        else:
            # intersection area of circle (r) with vertical strip of width slit_w through x=0
            w = slit_w
            r = hole_r
            if w / 2.0 >= r:
                overlap_area = math.pi * r * r
            else:
                x = w / 2.0
                overlap_area = 2.0 * (x * math.sqrt(max(r * r - x * x, 0.0)) + r * r * math.asin(x / r))
            overlap_vol = overlap_area * overlap_depth
    
        expected_vol = base_vol - hole_vol - slit_vol + overlap_vol
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / max(expected_vol, 1e-12)
        assert rel_err < 0.03, (
            f"Volume: expected ~{expected_vol:.9f}, got {actual_vol:.9f} (rel err {rel_err:.4f})"
        )
    
        # Feature presence sanity checks
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, f"Cylindrical faces: expected >=1 (hole wall), got {cyl_faces}"
    
        planar_faces = result.faces("%Plane").size()
        assert planar_faces >= 6, f"Planar faces: expected >=6, got {planar_faces}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00034100/gpt_generated.stl')
