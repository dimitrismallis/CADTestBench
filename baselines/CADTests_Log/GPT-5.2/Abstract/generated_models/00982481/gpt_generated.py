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
        # Parameters
        cyl_r = 10.0
        cyl_h = 30.0
    
        collar_r = 16.0          # larger than cylinder radius
        collar_h = 8.0
        collar_offset_down = 3.0  # place collar workplane near top (a bit below top face)
    
        TOL = 1e-3
    
        # --- Step 1: Create base cylinder by extruding a circle ---
        result = cq.Workplane("XY").circle(cyl_r).extrude(cyl_h)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_vol1 = math.pi * cyl_r**2 * cyl_h
        print("[Step 1 - Base cylinder]")
        print(f"  BoundingBox (xlen,ylen,zlen): ({bb1.xlen:.3f}, {bb1.ylen:.3f}, {bb1.zlen:.3f})")
        print(f"  Expected approx dims: ({2*cyl_r:.3f}, {2*cyl_r:.3f}, {cyl_h:.3f})")
        print(f"  Volume: {s1.Volume():.3f} (expected ~{expected_vol1:.3f})")
        print(f"  Faces total: {result.faces().size()} (expected: 3 for a simple cylinder)")
        print(f"  Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 1)")
        ok1 = (abs(bb1.xlen - 2*cyl_r) < 0.05 and abs(bb1.ylen - 2*cyl_r) < 0.05 and abs(bb1.zlen - cyl_h) < 0.05)
        print(f"  {'PASS' if ok1 else 'MISMATCH: base cylinder dimensions off'}")
    
        # --- Step 2: Create a larger circle near the top and extrude it (collar) ---
        # Place workplane on top face, then offset downward slightly so it's "near the top".
        collar_plane_offset = -collar_offset_down
        result = (
            result
            .faces(">Z").workplane(offset=collar_plane_offset)
            .circle(collar_r)
            .extrude(collar_h)  # combine=True by default; fuses to cylinder
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        # Expected overall extents:
        # - X/Y should now be governed by collar radius
        # - Z min remains at 0; Z max becomes cyl_h - collar_offset_down + collar_h
        expected_zmax2 = cyl_h - collar_offset_down + collar_h
        print("[Step 2 - Top collar (larger circle) extrude]")
        print(f"  BoundingBox (xmin,xmax): ({bb2.xmin:.3f}, {bb2.xmax:.3f}) (expected approx: {-collar_r:.3f}, {collar_r:.3f})")
        print(f"  BoundingBox (ymin,ymax): ({bb2.ymin:.3f}, {bb2.ymax:.3f}) (expected approx: {-collar_r:.3f}, {collar_r:.3f})")
        print(f"  BoundingBox (zmin,zmax): ({bb2.zmin:.3f}, {bb2.zmax:.3f}) (expected approx: 0.000, {expected_zmax2:.3f})")
        print(f"  BoundingBox (xlen,ylen,zlen): ({bb2.xlen:.3f}, {bb2.ylen:.3f}, {bb2.zlen:.3f})")
        print(f"  Volume: {s2.Volume():.3f} (should be > Step1 volume {s1.Volume():.3f})")
        print(f"  Faces total: {result.faces().size()} (should be >= 3)")
        print(f"  Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 2, cylinder + collar)")
        ok2 = (
            abs(bb2.xlen - 2*collar_r) < 0.05 and
            abs(bb2.ylen - 2*collar_r) < 0.05 and
            abs(bb2.zmin - 0.0) < 0.05 and
            abs(bb2.zmax - expected_zmax2) < 0.05 and
            s2.Volume() > s1.Volume()
        )
        print(f"  {'PASS' if ok2 else 'MISMATCH: collar placement/extrude seems off'}")
    
        # --- Final object verification ---
        final = result
        solid = final.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions checks
        assert abs(bb.xlen - 2*collar_r) < 0.05, f"Overall X size: expected {2*collar_r}, got {bb.xlen}"
        assert abs(bb.ylen - 2*collar_r) < 0.05, f"Overall Y size: expected {2*collar_r}, got {bb.ylen}"
    
        expected_zmin = 0.0
        expected_zmax = expected_zmax2
        assert abs(bb.zmin - expected_zmin) < 0.05, f"Overall Z min: expected {expected_zmin}, got {bb.zmin}"
        assert abs(bb.zmax - expected_zmax) < 0.05, f"Overall Z max: expected {expected_zmax}, got {bb.zmax}"
        assert abs(bb.zlen - (expected_zmax - expected_zmin)) < 0.05, f"Overall Z length: expected {expected_zmax-expected_zmin}, got {bb.zlen}"
    
        # Feature checks
        cyl_face_count = final.faces("%Cylinder").size()
        assert cyl_face_count >= 2, f"Cylindrical faces: expected at least 2 (base cylinder + collar), got {cyl_face_count}"
    
        # Volume sanity: must be between cylinder volume and cylinder+full collar volume (if no overlap)
        # Collar overlaps part of cylinder by collar_offset_down, so actual added volume is less than pi*r^2*h collar.
        base_vol = math.pi * cyl_r**2 * cyl_h
        collar_vol_full = math.pi * collar_r**2 * collar_h
        vol = solid.Volume()
        assert vol > base_vol * 1.05, f"Volume: expected noticeably > base cylinder ({base_vol:.3f}), got {vol:.3f}"
        assert vol < base_vol + collar_vol_full + 1e-6, (
            f"Volume: expected < base + full collar (overlap reduces volume). "
            f"Upper bound {base_vol + collar_vol_full:.3f}, got {vol:.3f}"
        )
    
        # Ensure it's a single solid
        assert final.solids().size() == 1, f"Expected 1 solid, got {final.solids().size()}"
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00982481/gpt_generated.stl')
