import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        # Trapezoid in XY plane:
        bottom_w = 60.0   # along X at y = -h/2
        top_w = 30.0      # along X at y = +h/2
        trap_h = 25.0     # along Y (distance between parallel sides)
        extrude_h = 40.0  # along Z
    
        # Derived values: place trapezoid centered on origin for symmetry
        yb = -trap_h / 2.0
        yt =  trap_h / 2.0
        xb1, xb2 = -bottom_w / 2.0, bottom_w / 2.0
        xt1, xt2 = -top_w / 2.0, top_w / 2.0
    
        # Analytic trapezoid area
        trap_area = (bottom_w + top_w) * 0.5 * trap_h
        expected_vol = trap_area * extrude_h
    
        # --- Step 1: Create a closed trapezoid wire on XY plane ---
        wp = (
            cq.Workplane("XY")
            .moveTo(xb1, yb)
            .lineTo(xb2, yb)
            .lineTo(xt2, yt)
            .lineTo(xt1, yt)
            .close()
        )
    
        # --- Debug: Step 1 ---
        print("[Step 1 - Trapezoid wire] Stack size:", wp.size(), "(expected: >=1 wire pending)")
        # No solid yet, so we avoid volume/bbox on wp.val() which would be a wire.
        # Still, we can check that we have exactly one wire on stack.
        wire_count = wp.wires().size()
        print(f"[Step 1 - Trapezoid wire] Wires selected: {wire_count} (expected: 1)")
        print(f"[Step 1 - Trapezoid wire] {'PASS' if wire_count == 1 else 'MISMATCH: wire not created correctly'}")
    
        # --- Step 2: Extrude the trapezoid to form a prism ---
        result = wp.extrude(extrude_h)
    
        # --- Debug: Step 2 ---
        solid = result.val()
        bb = solid.BoundingBox()
        print(f"[Step 2 - Extrude] BoundingBox (xlen,ylen,zlen): "
              f"({bb.xlen:.3f}, {bb.ylen:.3f}, {bb.zlen:.3f}) "
              f"(expected approx: ({bottom_w:.3f}, {trap_h:.3f}, {extrude_h:.3f}))")
        print(f"[Step 2 - Extrude] Volume: {solid.Volume():.3f} (expected: {expected_vol:.3f})")
        print(f"[Step 2 - Extrude] Faces: {result.faces().size()} (expected: 6)")
        print(f"[Step 2 - Extrude] Planar faces: {result.faces('%Plane').size()} (expected: 6)")
        print(f"[Step 2 - Extrude] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 0)")
        ok_dims = (abs(bb.zlen - extrude_h) < 1e-3 and abs(bb.ylen - trap_h) < 1e-3 and abs(bb.xlen - bottom_w) < 1e-3)
        ok_faces = (result.faces().size() == 6 and result.faces('%Plane').size() == 6)
        ok_vol = abs(solid.Volume() - expected_vol) / expected_vol < 1e-6
        print(f"[Step 2 - Extrude] {'PASS' if (ok_dims and ok_faces and ok_vol) else 'MISMATCH: extrusion result not as expected'}")
    
        # --- Final object verification ---
        TOL = 1e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions: X should match the larger base width; Y should match trapezoid height; Z should match extrude height
        assert abs(bb.zlen - extrude_h) < TOL, f"Z length: expected {extrude_h}, got {bb.zlen}"
        assert abs(bb.ylen - trap_h) < TOL, f"Y length: expected {trap_h}, got {bb.ylen}"
        assert abs(bb.xlen - bottom_w) < TOL, f"X length: expected {bottom_w}, got {bb.xlen}"
    
        # Volume check
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Face checks: extruded quadrilateral -> 6 faces, all planar
        face_count = result.faces().size()
        plane_faces = result.faces("%Plane").size()
        cyl_faces = result.faces("%Cylinder").size()
        assert face_count == 6, f"Face count: expected 6, got {face_count}"
        assert plane_faces == 6, f"Planar faces: expected 6, got {plane_faces}"
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Symmetry / centering sanity: since sketch was centered, center of bounding box should be near origin
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < TOL and abs(cbb.y) < TOL and abs(cbb.z - extrude_h/2.0) < TOL, (
            f"CenterOfBoundBox: expected ~(0,0,{extrude_h/2}), got ({cbb.x},{cbb.y},{cbb.z})"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00675952/gpt_generated.stl')
