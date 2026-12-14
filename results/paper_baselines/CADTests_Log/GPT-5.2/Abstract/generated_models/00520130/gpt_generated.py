import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        sq = 100.0          # square side length (X and Y)
        h = 20.0            # extrusion height magnitude
        side_w = sq / 5.0   # ~1/5 width of square
        eps = 0.05          # small overlap in X at the interface (no Z overlap)
        TOL = 1e-3
    
        # --- Step 1: Central large square, extruded +Z from XY plane ---
        result = cq.Workplane("XY").rect(sq, sq).extrude(h)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        exp_vol1 = sq * sq * h
        print("[Step 1 - Center square +Z] BoundingBox "
              f"x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f} "
              f"(expected {sq:.2f}, {sq:.2f}, {h:.2f})")
        print(f"[Step 1 - Center square +Z] zmin={bb1.zmin:.2f}, zmax={bb1.zmax:.2f} (expected 0.00, {h:.2f})")
        print(f"[Step 1 - Center square +Z] Volume={s1.Volume():.2f} (expected {exp_vol1:.2f})")
        print(f"[Step 1 - Center square +Z] Faces={result.faces().size()} (expected 6)")
        print("[Step 1 - Center square +Z] " +
              ("PASS" if (abs(bb1.xlen - sq) < TOL and abs(bb1.ylen - sq) < TOL and abs(bb1.zlen - h) < TOL
                         and abs(bb1.zmin - 0.0) < TOL and abs(bb1.zmax - h) < TOL)
               else "MISMATCH: dimensions or placement wrong"))
    
        # --- Step 2: Left & right side rectangles, extruded -Z and fused ---
        # Overlap in X (eps) ensures boolean fuse produces 1 solid even though Z ranges only touch at z=0.
        rib_width = side_w + eps
        x_left_center  = -(sq/2 + side_w/2) + eps/2
        x_right_center =  (sq/2 + side_w/2) - eps/2
    
        side_profiles = (
            cq.Workplane("XY")
            .pushPoints([(x_left_center, 0.0), (x_right_center, 0.0)])
            .rect(rib_width, sq)
            .extrude(-h)
        )
    
        result = result.union(side_profiles)
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        exp_x = sq + 2 * side_w      # still 140 overall
        exp_y = sq
        exp_z = 2 * h
        # No volumetric overlap (only touch at z=0), so volumes add:
        exp_vol2 = (sq * sq * h) + 2.0 * (rib_width * sq * h)
    
        print("[Step 2 - Side ribs -Z w/X-overlap] BoundingBox "
              f"x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f} "
              f"(expected {exp_x:.2f}, {exp_y:.2f}, {exp_z:.2f})")
        print(f"[Step 2 - Side ribs -Z w/X-overlap] zmin={bb2.zmin:.2f}, zmax={bb2.zmax:.2f} (expected {-h:.2f}, {h:.2f})")
        print(f"[Step 2 - Side ribs -Z w/X-overlap] Volume={s2.Volume():.2f} (expected {exp_vol2:.2f})")
        print(f"[Step 2 - Side ribs -Z w/X-overlap] Solids={result.solids().size()} (expected 1)")
        print(f"[Step 2 - Side ribs -Z w/X-overlap] Faces={result.faces().size()} (informational)")
        print("[Step 2 - Side ribs -Z w/X-overlap] " +
              ("PASS" if (abs(bb2.xlen - exp_x) < 0.02 and abs(bb2.ylen - exp_y) < 0.02 and abs(bb2.zlen - exp_z) < 0.02
                         and abs(bb2.zmin + h) < 0.02 and abs(bb2.zmax - h) < 0.02
                         and result.solids().size() == 1)
               else "MISMATCH: overall dims, Z extents, or solid count wrong"))
    
        # --- Final object verification ---
        final = result.val()
        bb = final.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - (sq + 2 * side_w)) < 0.02, f"X length: expected {sq + 2*side_w}, got {bb.xlen}"
        assert abs(bb.ylen - sq) < 0.01, f"Y length: expected {sq}, got {bb.ylen}"
        assert abs(bb.zlen - (2 * h)) < 0.01, f"Z length: expected {2*h}, got {bb.zlen}"
    
        # Z extents
        assert abs(bb.zmin - (-h)) < 0.01, f"Z min: expected {-h}, got {bb.zmin}"
        assert abs(bb.zmax - (h)) < 0.01, f"Z max: expected {h}, got {bb.zmax}"
    
        # Single fused solid
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Volume check (additive; no volumetric overlap)
        expected_vol = (sq * sq * h) + 2.0 * (rib_width * sq * h)
        actual_vol = final.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-9, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # No cylindrical features expected
        assert result.faces("%Cylinder").size() == 0, (
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        )
    
        # Inside/outside sanity checks
        assert final.isInside((0, 0, h/2)), "Expected point (0,0,h/2) to be inside solid"
        assert final.isInside((-(sq/2 + side_w/2), 0, -h/2)), "Expected point in left rib to be inside solid"
        assert not final.isInside(((sq/2 + side_w) + 1.0, 0, 0)), "Expected point beyond +X extent to be outside solid"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00520130/gpt_generated.stl')
