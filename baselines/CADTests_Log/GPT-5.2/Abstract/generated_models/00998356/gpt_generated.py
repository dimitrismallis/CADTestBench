import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    from cadquery import selectors
    
    
    def _bb_info(shape: cq.Shape) -> str:
        bb = shape.BoundingBox()
        return (
            f"xlen={bb.xlen:.3f}, ylen={bb.ylen:.3f}, zlen={bb.zlen:.3f} "
            f"(xmin={bb.xmin:.3f}, xmax={bb.xmax:.3f}, ymin={bb.ymin:.3f}, ymax={bb.ymax:.3f}, zmin={bb.zmin:.3f}, zmax={bb.zmax:.3f})"
        )
    
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        base_w = 80.0
        tri_h = 70.0
        bottom_fillet_r = 8.0
        top_cut_y = 60.0
        hole_d = 3.0
        hole_offset = 7.0
        thickness = 8.0
    
        p_left = (-base_w / 2.0, 0.0)
        p_right = (base_w / 2.0, 0.0)
        p_top = (0.0, tri_h)
    
        # Hole centers (2D)
        hl = (p_left[0] + hole_offset, p_left[1] + hole_offset * 0.6)
        hr = (p_right[0] - hole_offset, p_right[1] + hole_offset * 0.6)
        ht = (0.0, top_cut_y - hole_offset)
    
        # --- Step 1: Create 2D triangle wire on XY (pending wire) ---
        wp_tri = (
            cq.Workplane("XY")
            .moveTo(*p_left)
            .lineTo(*p_right)
            .lineTo(*p_top)
            .close()
        )
    
        # For debug, make a temporary face from the wire
        face1 = wp_tri.toPending().extrude(0.2, combine=False)
    
        # --- Debug: Step 1 ---
        s1 = face1.val()
        bb1 = s1.BoundingBox()
        print("[Step 1 - Triangle (temp thin)] BB:", _bb_info(s1))
        print(f"[Step 1 - Triangle (temp thin)] Volume: {s1.Volume():.3f}")
        print(f"[Step 1 - Triangle (temp thin)] Faces: {face1.faces().size()} (expected: 5)")
        print(
            "[Step 1 - Triangle (temp thin)]",
            "PASS" if abs(bb1.xlen - base_w) < 1e-6 and abs(bb1.ylen - tri_h) < 1e-6 else "MISMATCH: unexpected extents"
        )
    
        # --- Step 2: Fillet only bottom two corners on the 2D wire (use nearest-to-point vertex selection) ---
        vsel_left2d = selectors.NearestToPointSelector((p_left[0], p_left[1], 0.0))
        vsel_right2d = selectors.NearestToPointSelector((p_right[0], p_right[1], 0.0))
    
        wp_fillet = wp_tri.vertices(vsel_left2d).fillet(bottom_fillet_r)
        wp_fillet = wp_fillet.vertices(vsel_right2d).fillet(bottom_fillet_r)
    
        # Debug again via temporary thin extrude
        temp2 = wp_fillet.toPending().extrude(0.2, combine=False)
    
        # --- Debug: Step 2 ---
        s2 = temp2.val()
        bb2 = s2.BoundingBox()
        print("[Step 2 - Bottom corner fillets (temp thin)] BB:", _bb_info(s2))
        print(f"[Step 2 - Bottom corner fillets (temp thin)] Volume: {s2.Volume():.3f}")
        print(f"[Step 2 - Bottom corner fillets (temp thin)] Cylindrical faces: {temp2.faces('%Cylinder').size()} (expected: 2)")
        # Width should remain essentially base_w (fillet rounds corners but should not change extreme x at y=0)
        print(
            "[Step 2 - Bottom corner fillets (temp thin)]",
            "PASS" if abs(bb2.xlen - base_w) < 0.2 else f"MISMATCH: width changed too much (got {bb2.xlen:.3f})"
        )
    
        # --- Step 3: Cut off the top corner with a straight line (2D via intersect in thin solids) ---
        # Intersect filleted profile with rectangle y=[0..top_cut_y]
        prof_thin = wp_fillet.toPending().extrude(0.5, combine=False)
        cutter = (
            cq.Workplane("XY")
            .rect(base_w * 3.0, top_cut_y, centered=(True, False))  # y from 0..top_cut_y
            .extrude(1.0, combine=False)
        )
        trimmed_thin = prof_thin.intersect(cutter)
    
        # --- Debug: Step 3 ---
        s3 = trimmed_thin.val()
        bb3 = s3.BoundingBox()
        print("[Step 3 - Top cut (temp thin)] BB:", _bb_info(s3))
        print(f"[Step 3 - Top cut (temp thin)] Volume: {s3.Volume():.3f}")
        print(f"[Step 3 - Top cut (temp thin)] Faces: {trimmed_thin.faces().size()}")
        print(
            "[Step 3 - Top cut (temp thin)]",
            "PASS" if abs(bb3.ymax - top_cut_y) < 0.2 else f"MISMATCH: expected ymax~{top_cut_y}, got {bb3.ymax:.3f}"
        )
    
        # Extract final boundary wire from the top face of the trimmed thin solid
        boundary_wire = trimmed_thin.faces(">Z").wires().val()
    
        # --- Step 4: Extrude final body from z=0 ---
        result = cq.Workplane("XY").add(boundary_wire).toPending().extrude(thickness, combine=False)
    
        # --- Debug: Step 4 ---
        s4 = result.val()
        bb4 = s4.BoundingBox()
        print("[Step 4 - Extruded body] BB:", _bb_info(s4))
        print(f"[Step 4 - Extruded body] Volume: {s4.Volume():.3f}")
        print(f"[Step 4 - Extruded body] Faces: {result.faces().size()}")
        print(
            "[Step 4 - Extruded body]",
            "PASS" if abs(bb4.zmin - 0.0) < 1e-6 and abs(bb4.zlen - thickness) < 1e-6 else "MISMATCH: z placement/thickness"
        )
    
        # --- Step 5: Cut holes explicitly using circles + cutThruAll() ---
        result = (
            result.faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .pushPoints([hl, hr, ht])
            .circle(hole_d / 2.0)
            .cutThruAll()
        )
    
        # --- Debug: Step 5 ---
        s5 = result.val()
        bb5 = s5.BoundingBox()
        print("[Step 5 - Holes cut] BB:", _bb_info(s5))
        print(f"[Step 5 - Holes cut] Volume: {s5.Volume():.3f}")
        cyl5 = result.faces("%Cylinder").size()
        print(f"[Step 5 - Holes cut] Cylindrical faces: {cyl5} (expected: 3 holes + 2 fillets = 5)")
        print("[Step 5 - Holes cut]", "PASS" if cyl5 >= 5 else "MISMATCH: holes may be missing")
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zlen - thickness) < TOL, f"Thickness: expected {thickness}, got {bb.zlen}"
        assert abs(bb.ymax - top_cut_y) < 0.2, f"Top cut: expected ymax~{top_cut_y}, got {bb.ymax}"
        assert abs(bb.xlen - base_w) < 0.2, f"Width: expected ~{base_w}, got {bb.xlen}"
    
        cyl_faces_final = result.faces("%Cylinder").size()
        assert cyl_faces_final >= 5, f"Expected >=5 cylindrical faces (3 holes + fillets), got {cyl_faces_final}"
    
        # Volume check: top face area * thickness (top face includes holes)
        top_face = result.faces(">Z").val()
        expected_vol = top_face.Area() * thickness
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol if expected_vol > 0 else 0.0
        assert rel_err < 0.08, f"Volume mismatch: expected ~{expected_vol:.3f}, got {actual_vol:.3f}, rel_err={rel_err:.3f}"
    
        # Hole existence: line through hole center should hit at least 2 faces (top+bottom openings)
        for name, pt in [("left", hl), ("right", hr), ("top", ht)]:
            faces_hit = solid.facesIntersectedByLine((pt[0], pt[1], thickness / 2.0), (0, 0, 1))
            assert len(faces_hit) >= 2, f"Hole '{name}': expected >=2 faces hit, got {len(faces_hit)}"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00998356/gpt_generated.stl')
