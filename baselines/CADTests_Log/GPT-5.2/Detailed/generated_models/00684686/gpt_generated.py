import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def create_cad() -> cq.Workplane:
        # Units are treated as mm (CadQuery default), but we use the given "units" verbatim.
    
        # --- Parameters ---
        L = 0.231564  # X length
        W = 0.028954  # Y width
        H = 0.926255  # Z height
    
        hole_len_x = 0.12897   # hole size in X
        hole_h_z = 0.479215    # hole size in Z
        bottom_gap = 0.005463  # gap between hole bottom and part bottom (Z)
    
        translate_vec = (-0.050509, -0.014477, 0.286873)
    
        TOL = 1e-4  # tight tolerance given small dimensions
    
        # --- Step 1: Base rectangular plate (centered), extruded to height H ---
        result = cq.Workplane("XY").rect(L, W).extrude(H)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        exp_vol1 = L * W * H
        print("[Step 1 - Base plate]")
        print(f"  BoundingBox (x,y,z): ({bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f}) expected ({L:.6f}, {W:.6f}, {H:.6f})")
        print(f"  BB mins: x={bb1.xmin:.6f}, y={bb1.ymin:.6f}, z={bb1.zmin:.6f} (expected centered so approx -L/2,-W/2,0)")
        print(f"  Volume: {s1.Volume():.9f} expected {exp_vol1:.9f}")
        print(f"  Faces: {result.faces().size()} expected 6")
        print(
            "  PASS"
            if (abs(bb1.xlen - L) < TOL and abs(bb1.ylen - W) < TOL and abs(bb1.zlen - H) < TOL)
            else "  MISMATCH: base dimensions not as expected"
        )
    
        # --- Step 2: Rectangular hole cut (profile on a front/back face, cut through Y) ---
        # We cut through the width (Y direction) by sketching on a YZ face.
        # Place hole so that its bottom is (part bottom + bottom_gap).
        # Since part is from z=0..H, hole center Z = bottom_gap + hole_h_z/2.
        hole_center_z = bottom_gap + hole_h_z / 2.0
        # X is centered at 0 (middle of plate in X). Z is placed via .center(0, hole_center_z) in YZ plane.
        # On YZ workplane: 2D axes are Y (horizontal) and Z (vertical). We want rectangle in X-Z, not Y-Z.
        # Therefore: create a workplane on a face perpendicular to X (i.e., an XZ face)? Actually:
        # - To cut through Y, the cutting direction should be normal to the sketch plane = +/-Y.
        # - So sketch plane should be XZ (normal to Y), which is the faces "#Y" (the two large faces L x H).
        # We'll pick the face with max Y (">Y") and use its workplane (XZ plane).
        result = (
            result
            .faces(">Y").workplane(centerOption="CenterOfMass")
            .center(0, hole_center_z - H/2.0)  # workplane is at y=+W/2, XZ coordinates: x and z about face center
            .rect(hole_len_x, hole_h_z)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        cut_vol = hole_len_x * W * hole_h_z
        exp_vol2 = exp_vol1 - cut_vol
        cyl_faces = result.faces("%Cylinder").size()
        plane_faces = result.faces("%Plane").size()
        print("[Step 2 - Rectangular cutout]")
        print(f"  BoundingBox (x,y,z): ({bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f}) expected unchanged ({L:.6f}, {W:.6f}, {H:.6f})")
        print(f"  Volume: {s2.Volume():.9f} expected {exp_vol2:.9f} (base - rectangular prism cut)")
        print(f"  Faces total: {result.faces().size()} (should be > 6 after cut)")
        print(f"  Planar faces: {plane_faces} (expected all planar)")
        print(f"  Cylindrical faces: {cyl_faces} expected 0")
        # Check hole bottom z location by line intersection at x=0, y=0
        # The hole exists for z in [bottom_gap, bottom_gap+hole_h_z] at x within +/-hole_len_x/2.
        # We'll test a point that should be inside the void and verify solid.isInside is False.
        test_void_pt = (0, 0, bottom_gap + 0.5 * hole_h_z)
        inside_void = s2.isInside(test_void_pt, tolerance=1e-9)
        print(f"  isInside(test point in expected void {test_void_pt}): {inside_void} expected False")
        print(
            "  PASS"
            if (abs(bb2.xlen - L) < TOL and abs(bb2.ylen - W) < TOL and abs(bb2.zlen - H) < TOL
                and abs(s2.Volume() - exp_vol2) / exp_vol2 < 1e-3
                and cyl_faces == 0
                and inside_void is False)
            else "  MISMATCH: cutout check failed (dims/volume/face types/void test)"
        )
    
        # --- Step 3: Translate entire part ---
        result = result.translate(translate_vec)
    
        # --- Debug: Step 3 ---
        s3 = result.val()
        bb3 = s3.BoundingBox()
        print("[Step 3 - Translate]")
        print(f"  Translation: {translate_vec}")
        print(f"  BoundingBox mins: x={bb3.xmin:.6f}, y={bb3.ymin:.6f}, z={bb3.zmin:.6f}")
        print(f"  BoundingBox maxs: x={bb3.xmax:.6f}, y={bb3.ymax:.6f}, z={bb3.zmax:.6f}")
        print(f"  BoundingBox lens: ({bb3.xlen:.6f}, {bb3.ylen:.6f}, {bb3.zlen:.6f}) expected ({L:.6f}, {W:.6f}, {H:.6f})")
        # Expected mins after translation (base was centered in X/Y, and Z started at 0)
        exp_xmin = -L/2 + translate_vec[0]
        exp_xmax =  L/2 + translate_vec[0]
        exp_ymin = -W/2 + translate_vec[1]
        exp_ymax =  W/2 + translate_vec[1]
        exp_zmin = 0 + translate_vec[2]
        exp_zmax = H + translate_vec[2]
        print(f"  Expected mins: x={exp_xmin:.6f}, y={exp_ymin:.6f}, z={exp_zmin:.6f}")
        print(f"  Expected maxs: x={exp_xmax:.6f}, y={exp_ymax:.6f}, z={exp_zmax:.6f}")
        print(
            "  PASS"
            if (abs(bb3.xmin - exp_xmin) < TOL and abs(bb3.ymin - exp_ymin) < TOL and abs(bb3.zmin - exp_zmin) < TOL)
            else "  MISMATCH: translation bounding box mins not as expected"
        )
    
        # --- Final object verification ---
        final = result.val()
        bb = final.BoundingBox()
    
        # Overall size unchanged
        assert abs(bb.xlen - L) < TOL, f"X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Z height: expected {H}, got {bb.zlen}"
    
        # Translation placement via bounding box mins/maxs
        assert abs(bb.xmin - exp_xmin) < TOL, f"xmin: expected {exp_xmin}, got {bb.xmin}"
        assert abs(bb.xmax - exp_xmax) < TOL, f"xmax: expected {exp_xmax}, got {bb.xmax}"
        assert abs(bb.ymin - exp_ymin) < TOL, f"ymin: expected {exp_ymin}, got {bb.ymin}"
        assert abs(bb.ymax - exp_ymax) < TOL, f"ymax: expected {exp_ymax}, got {bb.ymax}"
        assert abs(bb.zmin - exp_zmin) < TOL, f"zmin: expected {exp_zmin}, got {bb.zmin}"
        assert abs(bb.zmax - exp_zmax) < TOL, f"zmax: expected {exp_zmax}, got {bb.zmax}"
    
        # Hole existence: point in the void should not be inside solid, point below void should be inside solid
        void_pt = (translate_vec[0], translate_vec[1], translate_vec[2] + bottom_gap + 0.5 * hole_h_z)
        solid_pt = (translate_vec[0], translate_vec[1], translate_vec[2] + 0.5 * bottom_gap)
        assert final.isInside(void_pt, tolerance=1e-9) is False, f"Void check: expected point {void_pt} to be outside solid (in hole)"
        assert final.isInside(solid_pt, tolerance=1e-9) is True, f"Solid check: expected point {solid_pt} to be inside solid (below hole)"
    
        # Volume check (base - cut prism)
        expected_vol = exp_vol1 - (hole_len_x * W * hole_h_z)
        actual_vol = final.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # All faces should be planar for a rectangular cut through a box
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        assert result.faces("%Plane").size() == result.faces().size(), (
            f"Planar faces: expected all planar; planar={result.faces('%Plane').size()} total={result.faces().size()}"
        )
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00684686/gpt_generated.stl')
