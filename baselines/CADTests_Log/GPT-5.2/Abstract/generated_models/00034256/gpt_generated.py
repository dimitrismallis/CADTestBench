import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # -------------------------
        # Parameters (mm)
        # -------------------------
        u_outer_w = 40.0
        u_outer_h = 30.0
        wall = 6.0
        opening_h = 12.0
    
        fill_h = 8.0
        cap_extra_w = 12.0
        cap_h = 6.0
        thickness = 12.0
    
        u_inner_w = u_outer_w - 2.0 * wall          # cavity width
        u_inner_h = u_outer_h - wall                # cavity height (would remove all the way up if centered)
        cap_w = u_outer_w + cap_extra_w
    
        # Placement for inner cavity cutout so that its TOP is below the outer top by opening_h
        inner_top_y = (u_outer_h / 2.0) - opening_h
        inner_center_y = inner_top_y - (u_inner_h / 2.0)
    
        # Fill block inside cavity near bottom
        cavity_bottom_y = (-u_outer_h / 2.0) + wall
        fill_center_y = cavity_bottom_y + fill_h / 2.0
        fill_w = u_inner_w * 0.9
    
        # Cap at very top, wider in X but within same Y as outer
        cap_center_y = (u_outer_h / 2.0) - (cap_h / 2.0)
    
        # -------------------------
        # Helper: build profile wires (outer + inner hole + additive fill + additive cap)
        # IMPORTANT: Use .center() offsets carefully and restore afterward.
        # -------------------------
        def build_profile() -> cq.Workplane:
            wp = cq.Workplane("XY")
    
            # Outer boundary wire
            wp = wp.rect(u_outer_w, u_outer_h)
    
            # Inner hole wire (must be fully inside outer in X/Y)
            wp = (
                wp
                .center(0, inner_center_y)
                .rect(u_inner_w, u_inner_h)
                .center(0, -inner_center_y)
            )
    
            # Fill (additive wire) inside cavity
            wp = (
                wp
                .center(0, fill_center_y)
                .rect(fill_w, fill_h)
                .center(0, -fill_center_y)
            )
    
            # Cap (additive wire) - wider in X, but keep within outer Y extent
            wp = (
                wp
                .center(0, cap_center_y)
                .rect(cap_w, cap_h)
                .center(0, -cap_center_y)
            )
    
            return wp
    
        # -------------------------
        # Step 1: U only (outer + inner hole)
        # -------------------------
        u_only = (
            cq.Workplane("XY")
            .rect(u_outer_w, u_outer_h)
            .center(0, inner_center_y).rect(u_inner_w, u_inner_h).center(0, -inner_center_y)
        )
        tmp1 = u_only.extrude(1.0)
    
        # --- Debug: Step 1 ---
        bb1 = tmp1.val().BoundingBox()
        print(f"[Step 1 - U only (extruded 1mm)] BB: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f} (expected {u_outer_w} x {u_outer_h} x 1)")
        print(f"[Step 1 - U only] Volume={tmp1.val().Volume():.2f}")
        print(f"[Step 1 - U only] Faces={tmp1.faces().size()}, PlanarFaces={tmp1.faces('%Plane').size()}")
        print(f"[Step 1 - U only] {'PASS' if abs(bb1.xlen-u_outer_w)<1e-2 and abs(bb1.ylen-u_outer_h)<1e-2 else 'MISMATCH: bounding box wrong'}")
    
        # -------------------------
        # Step 2: Add fill
        # -------------------------
        u_with_fill = (
            cq.Workplane("XY")
            .rect(u_outer_w, u_outer_h)
            .center(0, inner_center_y).rect(u_inner_w, u_inner_h).center(0, -inner_center_y)
            .center(0, fill_center_y).rect(fill_w, fill_h).center(0, -fill_center_y)
        )
        tmp2 = u_with_fill.extrude(1.0)
    
        # --- Debug: Step 2 ---
        bb2 = tmp2.val().BoundingBox()
        print(f"[Step 2 - Add fill (extruded 1mm)] BB: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f} (expected {u_outer_w} x {u_outer_h} x 1)")
        print(f"[Step 2 - Add fill] Volume={tmp2.val().Volume():.2f} (should be >= Step1 volume)")
        print(f"[Step 2 - Add fill] Faces={tmp2.faces().size()}")
        print(f"[Step 2 - Add fill] {'PASS' if tmp2.val().Volume() >= tmp1.val().Volume() - 1e-6 else 'MISMATCH: volume did not increase'}")
    
        # -------------------------
        # Step 3: Add cap wider than U (in X)
        # -------------------------
        prof3 = build_profile()
        tmp3 = prof3.extrude(1.0)
    
        # --- Debug: Step 3 ---
        bb3 = tmp3.val().BoundingBox()
        print(f"[Step 3 - Add cap (extruded 1mm)] BB: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f} (expected x={cap_w}, y={u_outer_h}, z=1)")
        print(f"[Step 3 - Add cap] Volume={tmp3.val().Volume():.2f} (should be >= Step2 volume)")
        print(f"[Step 3 - Add cap] Faces={tmp3.faces().size()}")
        print(f"[Step 3 - Add cap] {'PASS' if abs(bb3.xlen-cap_w)<1e-2 and abs(bb3.ylen-u_outer_h)<1e-2 else 'MISMATCH: cap/overall dims wrong'}")
    
        # -------------------------
        # Step 4: Final extrude (rebuild profile; debug extrude consumed wires)
        # -------------------------
        result = build_profile().extrude(thickness)
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        print(f"[Step 4 - Final extrude] BB: x={bb4.xlen:.2f}, y={bb4.ylen:.2f}, z={bb4.zlen:.2f} (expected x={cap_w}, y={u_outer_h}, z={thickness})")
        print(f"[Step 4 - Final extrude] Volume={result.val().Volume():.2f}")
        print(f"[Step 4 - Final extrude] Faces={result.faces().size()}, CylFaces={result.faces('%Cylinder').size()}")
        print(f"[Step 4 - Final extrude] {'PASS' if abs(bb4.zlen-thickness)<1e-2 else 'MISMATCH: extrusion thickness'}")
    
        # -------------------------
        # Final object verification
        # -------------------------
        TOL = 1e-2
        bb = result.val().BoundingBox()
    
        assert abs(bb.xlen - cap_w) < TOL, f"Overall X: expected {cap_w}, got {bb.xlen}"
        assert abs(bb.ylen - u_outer_h) < TOL, f"Overall Y: expected {u_outer_h}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Overall Z: expected {thickness}, got {bb.zlen}"
    
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
        assert result.faces("%Cylinder").size() == 0, f"Expected 0 cylindrical faces, got {result.faces('%Cylinder').size()}"
    
        # Volume check (approx). Cap adds only the overhang beyond outer width.
        outer_area = u_outer_w * u_outer_h
        inner_area = u_inner_w * u_inner_h
        fill_area = fill_w * fill_h
        cap_area_extra = (cap_w - u_outer_w) * cap_h
        expected_area = (outer_area - inner_area) + fill_area + cap_area_extra
        expected_vol = expected_area * thickness
    
        actual_vol = result.val().Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.10, f"Volume: expected ~{expected_vol:.2f}, got {actual_vol:.2f} (rel err {rel_err:.3f})"
    
        c = result.val().Center()
        assert abs(c.x) < 0.5, f"Center X: expected near 0, got {c.x}"
        assert abs(c.z - thickness / 2.0) < 0.5, f"Center Z: expected near {thickness/2.0}, got {c.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00034256/gpt_generated.stl')
