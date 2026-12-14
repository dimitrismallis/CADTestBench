import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        outer_d = 80.0
        inner_d = 60.0
        height = 50.0
        cap_thk = 3.0  # thickness of closing disk at the bottom (added upward inside)
    
        ro = outer_d / 2.0
        ri = inner_d / 2.0
    
        TOL = 1e-2
    
        # --- Step 1: Create annulus sketch and extrude (hollow cylinder / tube) ---
        tube = (
            cq.Workplane("XY")
            .circle(ro)
            .circle(ri)
            .extrude(height)
        )
    
        # --- Debug: Step 1 ---
        tube_solid = tube.val()
        bb = tube_solid.BoundingBox()
        expected_vol_tube = math.pi * (ro**2 - ri**2) * height
        print("[Step 1 - Tube] BoundingBox (x,y,z): "
              f"{bb.xlen:.2f}, {bb.ylen:.2f}, {bb.zlen:.2f}  "
              f"(expected: {outer_d:.2f}, {outer_d:.2f}, {height:.2f})")
        print(f"[Step 1 - Tube] zmin={bb.zmin:.2f}, zmax={bb.zmax:.2f} (expected: 0.00..{height:.2f})")
        print(f"[Step 1 - Tube] Volume: {tube_solid.Volume():.2f} (expected ~{expected_vol_tube:.2f})")
        print(f"[Step 1 - Tube] Faces: {tube.faces().size()} (expected: 4)")
        print(f"[Step 1 - Tube] Planar faces: {tube.faces('%Plane').size()} (expected: 2)")
        print(f"[Step 1 - Tube] Cylindrical faces: {tube.faces('%Cylinder').size()} (expected: 2)")
        print("[Step 1 - Tube] " +
              ("PASS" if (abs(bb.xlen-outer_d) < TOL and abs(bb.ylen-outer_d) < TOL and abs(bb.zlen-height) < TOL)
               else "MISMATCH: overall tube dimensions"))
    
        # --- Step 2: Add bottom circle cap to close the cylinder ---
        # Sketch a circle on the bottom face (z=0) and extrude upward (invert=True) to close the bore.
        # Note: Only the central bore area (0..ri) contributes new volume; the annulus region overlaps existing wall.
        result = (
            tube
            .faces("<Z")
            .workplane(centerOption="CenterOfMass", invert=True)
            .circle(ro)
            .extrude(cap_thk, combine=True)
        )
    
        # --- Debug: Step 2 ---
        res_solid = result.val()
        bb2 = res_solid.BoundingBox()
        # Net added volume is the previously-empty bore: pi*ri^2*cap_thk
        expected_vol_added = math.pi * (ri**2) * cap_thk
        expected_vol_total = expected_vol_tube + expected_vol_added
        print("[Step 2 - Bottom cap] BoundingBox (x,y,z): "
              f"{bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f}  "
              f"(expected: {outer_d:.2f}, {outer_d:.2f}, {height:.2f})")
        print(f"[Step 2 - Bottom cap] zmin={bb2.zmin:.2f}, zmax={bb2.zmax:.2f} (expected: 0.00..{height:.2f})")
        print(f"[Step 2 - Bottom cap] Volume: {res_solid.Volume():.2f} (expected ~{expected_vol_total:.2f})")
        print(f"[Step 2 - Bottom cap] Faces: {result.faces().size()} (expected: >=4)")
        print(f"[Step 2 - Bottom cap] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 2)")
        print("[Step 2 - Bottom cap] " +
              ("PASS" if (abs(bb2.xlen-outer_d) < TOL and abs(bb2.ylen-outer_d) < TOL and abs(bb2.zlen-height) < TOL and abs(bb2.zmin-0.0) < TOL)
               else "MISMATCH: dimensions or bottom location after cap"))
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size (cap is inside, so external bbox stays 80x80x50, bottom at z=0)
        assert abs(bb.xlen - outer_d) < TOL, f"X size: expected {outer_d}, got {bb.xlen}"
        assert abs(bb.ylen - outer_d) < TOL, f"Y size: expected {outer_d}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Z size: expected {height}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Bottom at z=0 expected, got zmin={bb.zmin}"
        assert abs(bb.zmax - height) < TOL, f"Top at z={height} expected, got zmax={bb.zmax}"
    
        # Single solid
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Still 2 cylindrical faces: outer wall and inner bore wall
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (inner+outer), got {cyl_faces}"
    
        # Bottom closed: point in bore near bottom should now be inside
        assert solid.isInside((0, 0, cap_thk * 0.5), tolerance=1e-6), \
            "Expected bottom center (within cap thickness) to be inside solid after adding cap"
    
        # Above cap thickness, bore should be hollow again
        assert not solid.isInside((0, 0, cap_thk + 1.0), tolerance=1e-6), \
            "Expected bore center above cap to be outside (hollow interior)"
    
        # Volume check: tube + (bore disk) for cap thickness
        expected_vol = expected_vol_total
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.02, f"Volume: expected ~{expected_vol:.2f}, got {actual_vol:.2f} (rel err {rel_err:.3f})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00520675/gpt_generated.stl')
