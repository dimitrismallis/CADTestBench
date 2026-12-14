import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        TOL = 1e-2
    
        # -------------------------
        # Parameters (mm)
        # -------------------------
        extrude_thickness = 20.0
    
        # Center triangle is equilateral
        base_center = 60.0
        h_center = (math.sqrt(3) / 2.0) * base_center  # equilateral height
    
        # Side triangles are acute scalene
        base_left = 45.0
        base_right = 50.0
    
        # Apex x strictly within each base interval to keep base angles acute
        apex_left = (-25.0, 32.0)    # base interval [-45, 0]
        apex_right = (85.0, 30.0)    # base interval [60, 110]
    
        # Baseline endpoints/valleys
        x0 = -base_left
        x1 = 0.0
        x2 = base_center
        x3 = base_center + base_right
    
        apex_center = (base_center / 2.0, h_center)
    
        # Expected envelope
        expected_xlen = x3 - x0
        expected_ymax = max(apex_left[1], apex_center[1], apex_right[1])
    
        # Expected 2D area = sum of triangle areas (they share only edges)
        area_left = 0.5 * base_left * apex_left[1]
        area_center = 0.5 * base_center * h_center
        area_right = 0.5 * base_right * apex_right[1]
        expected_area = area_left + area_center + area_right
        expected_vol = expected_area * extrude_thickness
    
        # -------------------------
        # Step 1: Build closed 2D profile (single wire) of the 3 connected triangles
        # -------------------------
        pts = [
            (x0, 0.0),
            apex_left,
            (x1, 0.0),
            apex_center,
            (x2, 0.0),
            apex_right,
            (x3, 0.0),
            (x0, 0.0),  # explicitly close polyline
        ]
    
        profile_wp = cq.Workplane("XY").polyline(pts).close()
    
        # --- Debug: Step 1 ---
        # Build a small temporary solid to reliably query a *single* cap face area and bbox.
        tmp_solid = cq.Workplane("XY").polyline(pts).close().extrude(1.0)
    
        cap_face = tmp_solid.faces(">Z").val()  # a single planar face
        cap_bb = cap_face.BoundingBox()
        cap_area = cap_face.Area()
    
        print("[Step 1 - 2D profile (checked via temp 1mm extrude top cap face)] "
              f"BoundingBox xlen={cap_bb.xlen:.3f}, ylen={cap_bb.ylen:.3f}, zlen={cap_bb.zlen:.3f} "
              f"(expected xlen~{expected_xlen:.3f}, ylen~{expected_ymax:.3f}, zlen~0)")
        print(f"[Step 1 - 2D profile] Cap face area={cap_area:.3f} (expected ~{expected_area:.3f})")
        print(f"[Step 1 - 2D profile] Profile edges count={profile_wp.edges().size()} (expected 7 unique edges)")
        ok_area = abs(cap_area - expected_area) / expected_area < 0.02
        ok_bb = (abs(cap_bb.xlen - expected_xlen) < 5*TOL and abs(cap_bb.ymax - expected_ymax) < 5*TOL and abs(cap_bb.zlen) < 1e-6)
        print("[Step 1 - 2D profile] " + ("PASS" if (ok_area and ok_bb) else "MISMATCH: profile bbox/area not as expected"))
    
        # -------------------------
        # Step 2: Extrude to 3D solid
        # -------------------------
        result = profile_wp.extrude(extrude_thickness)
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        vol2 = solid2.Volume()
        print("[Step 2 - Extrude] BoundingBox "
              f"xlen={bb2.xlen:.3f}, ylen={bb2.ylen:.3f}, zlen={bb2.zlen:.3f} "
              f"(expected xlen~{expected_xlen:.3f}, ylen~{expected_ymax:.3f}, zlen~{extrude_thickness:.3f})")
        print(f"[Step 2 - Extrude] Volume={vol2:.3f} (expected ~{expected_vol:.3f})")
        print(f"[Step 2 - Extrude] Solids={result.solids().size()} (expected 1)")
        print(f"[Step 2 - Extrude] Faces total={result.faces().size()} (expected 9: 2 caps + 7 side faces)")
        print(f"[Step 2 - Extrude] Planar faces={result.faces('%Plane').size()} (expected all planar, i.e. 9)")
        print(f"[Step 2 - Extrude] Cylindrical faces={result.faces('%Cylinder').size()} (expected 0)")
        ok_dims = (abs(bb2.xlen - expected_xlen) < 5*TOL and abs(bb2.ymax - expected_ymax) < 5*TOL and abs(bb2.zlen - extrude_thickness) < 5*TOL)
        ok_vol = abs(vol2 - expected_vol) / expected_vol < 0.02
        print("[Step 2 - Extrude] " + ("PASS" if (ok_dims and ok_vol and result.solids().size() == 1) else "MISMATCH: extrude result off"))
    
        # -------------------------
        # Final object verification
        # -------------------------
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
        assert abs(bb.xlen - expected_xlen) < 5*TOL, f"X length: expected {expected_xlen}, got {bb.xlen}"
        assert abs(bb.ymin - 0.0) < 1e-6, f"Y min (baseline): expected 0, got {bb.ymin}"
        assert abs(bb.ymax - expected_ymax) < 5*TOL, f"Y max: expected {expected_ymax}, got {bb.ymax}"
        assert abs(bb.zmin - 0.0) < 1e-6, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - extrude_thickness) < 5*TOL, f"Z max: expected {extrude_thickness}, got {bb.zmax}"
        assert result.faces("%Cylinder").size() == 0, f"Expected 0 cylindrical faces, got {result.faces('%Cylinder').size()}"
        assert abs(vol - expected_vol) / expected_vol < 0.02, f"Volume: expected ~{expected_vol}, got {vol}"
        assert result.faces("|Z").size() == 2, f"Expected 2 faces parallel to XY (|Z), got {result.faces('|Z').size()}"
        assert result.faces("%Plane").size() == 9, f"Expected 9 planar faces, got {result.faces('%Plane').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00671898/gpt_generated.stl')
