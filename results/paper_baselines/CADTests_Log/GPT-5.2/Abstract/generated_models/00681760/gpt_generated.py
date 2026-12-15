import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # ---------------------------
        # Parameters (mm)
        # ---------------------------
        rect_long = 80.0   # rectangle long side along X
        rect_short = 40.0  # rectangle short side along Y
    
        trap_long = rect_long   # longer base equals rectangle long side
        trap_short = 50.0       # shorter base attaches to rectangle edge
        trap_height = 25.0
    
        extrude_h = 120.0       # "large amount"
    
        # Derived
        half_L = trap_long / 2.0
        half_S = trap_short / 2.0
        y0 = rect_short / 2.0   # top edge of rectangle (attachment line)
    
        # Trapezium points, CCW, with short base on y=y0
        trap_pts = [(-half_S, y0), (half_S, y0), (half_L, y0 + trap_height), (-half_L, y0 + trap_height)]
    
        rect_area = rect_long * rect_short
        trap_area = (trap_long + trap_short) / 2.0 * trap_height
        expected_area = rect_area + trap_area
    
        expected_ylen = rect_short + trap_height  # overall Y extent
    
        TOL = 1e-2
    
        # ---------------------------
        # Step 1: Rectangle-only debug solid (thin extrusion)
        # ---------------------------
        rect_debug = cq.Workplane("XY").rect(rect_long, rect_short).extrude(0.1)
    
        # --- Debug: Step 1 ---
        bb1 = rect_debug.val().BoundingBox()
        vol1 = rect_debug.val().Volume()
        expected_vol1 = rect_area * 0.1
        print("[Step 1 - Rectangle debug] BoundingBox (x,y,z) "
              f"= ({bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f}); expected ({rect_long:.2f}, {rect_short:.2f}, 0.10)")
        print(f"[Step 1 - Rectangle debug] Volume = {vol1:.2f}; expected {expected_vol1:.2f}")
        print(f"[Step 1 - Rectangle debug] Faces = {rect_debug.faces().size()} (expected 6)")
        print(f"[Step 1 - Rectangle debug] "
              f"{'PASS' if (abs(bb1.xlen-rect_long) < TOL and abs(bb1.ylen-rect_short) < TOL and abs(bb1.zlen-0.1) < 1e-6) else 'MISMATCH: rectangle dims'}")
    
        # ---------------------------
        # Step 2: Build combined 2D profile (rectangle + trapezium) and debug as thin solid
        # Important: do NOT call .close() after .rect(); rect() is already closed.
        # ---------------------------
        profile_thin = (
            cq.Workplane("XY")
            .rect(rect_long, rect_short)  # closed wire already
            # create trapezium as a second wire and close it
            .moveTo(trap_pts[0][0], trap_pts[0][1])
            .lineTo(trap_pts[1][0], trap_pts[1][1])
            .lineTo(trap_pts[2][0], trap_pts[2][1])
            .lineTo(trap_pts[3][0], trap_pts[3][1])
            .close()
            .combine()
            .extrude(0.1)
        )
    
        # --- Debug: Step 2 ---
        bb2 = profile_thin.val().BoundingBox()
        vol2 = profile_thin.val().Volume()
        expected_vol2 = expected_area * 0.1
        print("[Step 2 - Combined footprint debug] BoundingBox (x,y,z) "
              f"= ({bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f}); expected ({rect_long:.2f}, {expected_ylen:.2f}, 0.10)")
        print(f"[Step 2 - Combined footprint debug] Volume = {vol2:.2f}; expected {expected_vol2:.2f}")
        print(f"[Step 2 - Combined footprint debug] Faces = {profile_thin.faces().size()}")
        print(f"[Step 2 - Combined footprint debug] "
              f"{'PASS' if (abs(bb2.xlen-rect_long) < TOL and abs(bb2.ylen-expected_ylen) < TOL) else 'MISMATCH: combined dims'}")
    
        # ---------------------------
        # Step 3: Final extrusion (large amount)
        # ---------------------------
        result = (
            cq.Workplane("XY")
            .rect(rect_long, rect_short)
            .moveTo(trap_pts[0][0], trap_pts[0][1])
            .lineTo(trap_pts[1][0], trap_pts[1][1])
            .lineTo(trap_pts[2][0], trap_pts[2][1])
            .lineTo(trap_pts[3][0], trap_pts[3][1])
            .close()
            .combine()
            .extrude(extrude_h)
        )
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        expected_vol3 = expected_area * extrude_h
        print("[Step 3 - Final solid] BoundingBox (x,y,z) "
              f"= ({bb3.xlen:.2f}, {bb3.ylen:.2f}, {bb3.zlen:.2f}); expected ({rect_long:.2f}, {expected_ylen:.2f}, {extrude_h:.2f})")
        print(f"[Step 3 - Final solid] Volume = {vol3:.2f}; expected {expected_vol3:.2f}")
        print(f"[Step 3 - Final solid] Faces = {result.faces().size()}")
        print(f"[Step 3 - Final solid] Cylindrical faces = {result.faces('%Cylinder').size()} (expected 0)")
        print(f"[Step 3 - Final solid] "
              f"{'PASS' if (abs(bb3.xlen-rect_long) < TOL and abs(bb3.ylen-expected_ylen) < TOL and abs(bb3.zlen-extrude_h) < TOL) else 'MISMATCH: final dims'}")
    
        # ---------------------------
        # Final object verification
        # ---------------------------
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        assert abs(bb.xlen - rect_long) < TOL, f"X length: expected {rect_long}, got {bb.xlen}"
        assert abs(bb.ylen - expected_ylen) < TOL, f"Y length: expected {expected_ylen}, got {bb.ylen}"
        assert abs(bb.zlen - extrude_h) < TOL, f"Z length: expected {extrude_h}, got {bb.zlen}"
    
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - extrude_h) < TOL, f"Z max: expected {extrude_h}, got {bb.zmax}"
    
        expected_vol = expected_area * extrude_h
        rel_err = abs(solid.Volume() - expected_vol) / expected_vol
        assert rel_err < 0.01, f"Volume: expected {expected_vol:.3f}, got {solid.Volume():.3f} (rel err {rel_err:.4f})"
    
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        plane_faces = result.faces("%Plane").size()
        total_faces = result.faces().size()
        assert plane_faces == total_faces, f"Planar faces: expected {total_faces}, got {plane_faces}"
    
        # Should have exactly two faces parallel to XY plane: bottom and top caps
        z_parallel = result.faces("|Z").size()
        assert z_parallel == 2, f"Faces parallel to XY (|Z): expected 2 (top+bottom), got {z_parallel}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00681760/gpt_generated.stl')
