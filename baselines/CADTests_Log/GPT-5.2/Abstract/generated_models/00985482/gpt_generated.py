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
        # Parameters (mm)
        height = 20.0
    
        # Outer trapezoid (2D, in XY)
        outer_top_w = 60.0     # width at +Y
        outer_bot_w = 100.0    # width at -Y
        outer_h = 50.0         # total height in Y
    
        # Inner trapezoid (hole) slightly smaller
        margin_w = 10.0
        margin_h = 10.0
        inner_top_w = outer_top_w - 2 * margin_w
        inner_bot_w = outer_bot_w - 2 * margin_w
        inner_h = outer_h - 2 * margin_h
    
        # Derived Y coordinates
        oy_top = outer_h / 2.0
        oy_bot = -outer_h / 2.0
        iy_top = inner_h / 2.0
        iy_bot = -inner_h / 2.0
    
        # Outer trapezoid points (CCW)
        outer_pts = [
            (-outer_bot_w / 2.0, oy_bot),
            ( outer_bot_w / 2.0, oy_bot),
            ( outer_top_w / 2.0, oy_top),
            (-outer_top_w / 2.0, oy_top),
        ]
    
        inner_pts = [
            (-inner_bot_w / 2.0, iy_bot),
            ( inner_bot_w / 2.0, iy_bot),
            ( inner_top_w / 2.0, iy_top),
            (-inner_top_w / 2.0, iy_top),
        ]
    
        # --- Step 1: Outer trapezoid sketch + extrude ---
        result = (
            cq.Workplane("XY")
            .polyline(outer_pts).close()
            .extrude(height)
        )
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        exp_xlen1 = outer_bot_w
        exp_ylen1 = outer_h
        exp_zlen1 = height
        outer_area = (outer_top_w + outer_bot_w) / 2.0 * outer_h
        exp_vol1 = outer_area * height
    
        print("[Step 1 - Outer trapezoid extrude] BoundingBox:"
              f" xlen={bb1.xlen:.2f} (exp {exp_xlen1:.2f}),"
              f" ylen={bb1.ylen:.2f} (exp {exp_ylen1:.2f}),"
              f" zlen={bb1.zlen:.2f} (exp {exp_zlen1:.2f})")
        print(f"[Step 1 - Outer trapezoid extrude] Volume: {s1.Volume():.2f} (exp {exp_vol1:.2f})")
        print(f"[Step 1 - Outer trapezoid extrude] Faces: {result.faces().size()} (exp ~6 for a simple prism)")
        print("[Step 1 - Outer trapezoid extrude] "
              + ("PASS" if (abs(bb1.xlen - exp_xlen1) < 0.05 and abs(bb1.ylen - exp_ylen1) < 0.05 and abs(bb1.zlen - exp_zlen1) < 0.05)
                 else "MISMATCH: overall dimensions not as expected"))
    
        # --- Step 2: Inner trapezoid sketch on top face + cut through all (hole) ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .polyline(inner_pts).close()
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        inner_area = (inner_top_w + inner_bot_w) / 2.0 * inner_h
        exp_vol2 = exp_vol1 - inner_area * height
    
        cyl_faces = result.faces("%Cylinder").size()
        planar_faces = result.faces("%Plane").size()
        total_faces = result.faces().size()
    
        print("[Step 2 - Trapezoid through-hole] BoundingBox:"
              f" xlen={bb2.xlen:.2f} (exp {exp_xlen1:.2f}),"
              f" ylen={bb2.ylen:.2f} (exp {exp_ylen1:.2f}),"
              f" zlen={bb2.zlen:.2f} (exp {exp_zlen1:.2f})")
        print(f"[Step 2 - Trapezoid through-hole] Volume: {s2.Volume():.2f} (exp {exp_vol2:.2f})")
        print(f"[Step 2 - Trapezoid through-hole] Faces: total={total_faces}, planar={planar_faces}, cylindrical={cyl_faces} (exp cylindrical=0)")
        exp_faces2 = 10
        print("[Step 2 - Trapezoid through-hole] "
              + ("PASS" if (abs(bb2.xlen - exp_xlen1) < 0.05 and abs(bb2.ylen - exp_ylen1) < 0.05 and abs(bb2.zlen - exp_zlen1) < 0.05 and cyl_faces == 0 and total_faces == exp_faces2)
                 else "MISMATCH: unexpected dimensions/faces"))
    
        # --- Final object verification ---
        TOL = 0.1
        VOL_REL_TOL = 0.03
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert abs(bb.xlen - outer_bot_w) < TOL, f"X length: expected {outer_bot_w}, got {bb.xlen}"
        assert abs(bb.ylen - outer_h) < TOL, f"Y length: expected {outer_h}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Z length: expected {height}, got {bb.zlen}"
    
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - height) < TOL, f"Z max: expected {height}, got {bb.zmax}"
        assert abs((bb.xmin + bb.xmax) / 2.0) < TOL, f"X center: expected 0, got {(bb.xmin + bb.xmax)/2.0}"
        assert abs((bb.ymin + bb.ymax) / 2.0) < TOL, f"Y center: expected 0, got {(bb.ymin + bb.ymax)/2.0}"
    
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        assert result.faces().size() == 10, f"Total faces: expected 10, got {result.faces().size()}"
    
        expected_vol = exp_vol1 - inner_area * height
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < VOL_REL_TOL, f"Volume: expected {expected_vol:.2f}, got {actual_vol:.2f} (rel err {rel_err:.3f})"
    
        # Hole existence check: center point should be outside (void)
        assert not solid.isInside((0, 0, height / 2.0), tolerance=1e-6), (
            "Hole check: expected center point to be outside (in hole), but it is inside solid"
        )
    
        # Material existence check: choose point guaranteed outside hole and inside solid near the bottom half
        # At y close to bottom, outer is wide (half-width ~50), hole half-width there is ~40.
        material_pt = (0.0, oy_bot + 2.0, height / 2.0)  # y=-23, inside outer; x=0 is outside the hole at that y because hole exists only between y=-15..+15
        assert solid.isInside(material_pt, tolerance=1e-6), (
            f"Material check: expected point {material_pt} to be inside solid, but it is not"
        )
    
        # Line-intersection sanity:
        # - Through-hole line at center should intersect 0 faces (line passes entirely through void, never entering solid)
        # - Line in material region should intersect 2 faces (enter at bottom, exit at top)
        faces_center_line = solid.facesIntersectedByLine((0, 0, height / 2.0), (0, 0, 1))
        faces_material_line = solid.facesIntersectedByLine(material_pt, (0, 0, 1))
    
        assert len(faces_center_line) == 0, (
            f"Center vertical line: expected 0 intersected faces (hole), got {len(faces_center_line)}"
        )
        assert len(faces_material_line) == 2, (
            f"Material vertical line: expected 2 intersected faces (enter/exit), got {len(faces_material_line)}"
        )
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00985482/gpt_generated.stl')
