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
        # --- Parameters ---
        length = 0.058594       # short dimension (X)
        width  = 0.75           # long dimension (Y)
        height = 0.216797       # extrusion height (Z)
        fillet_radius = height - 0.1875  # = 0.029297
    
        half_l = length / 2   # 0.029297
        half_w = width / 2    # 0.375
    
        print(f"[Params] length={length}, width={width}, height={height}, fillet_radius={fillet_radius:.6f}")
        print(f"[Params] half_l={half_l:.6f}, fillet_radius={fillet_radius:.6f}")
        print(f"[Params] fillet_radius == half_l: {abs(fillet_radius - half_l) < 1e-6}")
    
        # --- Step 1: Create 2D sketch with rectangle and two filleted corners ---
        # Rectangle centered at origin: X from -half_l to +half_l, Y from -half_w to +half_w
        # Fillet the two corners at the +Y end (top short edge)
        # Since fillet_radius == half_l, the two quarter-circles merge into one semicircle visually,
        # but the volume removed is: 2 * (r^2 - pi*r^2/4) per corner (square minus quarter circle)
    
        sketch_with_fillet = (
            cq.Sketch()
            .polygon([
                (-half_l, -half_w),
                ( half_l, -half_w),
                ( half_l,  half_w),
                (-half_l,  half_w),
            ])
            .reset()
            .vertices(">Y")   # select top two vertices (max Y)
            .fillet(fillet_radius)
        )
    
        # --- Debug: Step 1 ---
        print(f"[Step 1 - Sketch] Sketch with fillet created, fillet_radius={fillet_radius:.6f}")
    
        # --- Step 2: Extrude the sketch to create 3D object ---
        result = (
            cq.Workplane("XY")
            .placeSketch(sketch_with_fillet)
            .extrude(height)
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        face_count = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
    
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 2 - Extrude] Expected:    x={length:.6f}, y={width:.6f}, z={height:.6f}")
        print(f"[Step 2 - Extrude] X match: {'PASS' if abs(bb.xlen - length) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Y match: {'PASS' if abs(bb.ylen - width) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Z match: {'PASS' if abs(bb.zlen - height) < 0.001 else 'MISMATCH'}")
    
        # Volume calculation (correct formula):
        # Each fillet corner removes: (square corner r×r) and adds back (quarter circle pi*r^2/4)
        # Net area removed per corner = r^2 - pi*r^2/4 = r^2*(1 - pi/4)
        # Two corners: total_area_removed = 2 * r^2 * (1 - pi/4)
        r = fillet_radius
        rect_vol = length * width * height
        area_removed_per_corner = r**2 - (math.pi * r**2 / 4)
        total_area_removed = 2 * area_removed_per_corner
        expected_vol = rect_vol - total_area_removed * height
    
        print(f"[Step 2 - Extrude] Volume: {vol:.8f}")
        print(f"[Step 2 - Extrude] Rect volume (no fillet): {rect_vol:.8f}")
        print(f"[Step 2 - Extrude] Area removed per corner: {area_removed_per_corner:.8f}")
        print(f"[Step 2 - Extrude] Total area removed: {total_area_removed:.8f}")
        print(f"[Step 2 - Extrude] Expected volume (2 corners filleted): {expected_vol:.8f}")
        vol_rel_err = abs(vol - expected_vol) / rect_vol
        print(f"[Step 2 - Extrude] Volume relative error: {vol_rel_err:.6f}")
        print(f"[Step 2 - Extrude] Volume match: {'PASS' if vol_rel_err < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Face count: {face_count}")
        # Expected faces: bottom(1) + top(1) + 2 long sides(2) + 1 flat short end(1) + 1 semicylinder(1) = 6
        print(f"[Step 2 - Extrude] Face count match: {'PASS' if face_count == 6 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Cylindrical faces: {cyl_faces}")
        print(f"[Step 2 - Extrude] Cyl faces match: {'PASS' if cyl_faces == 1 else 'MISMATCH'}")
    
        circ_edges = result.edges("%Circle").size()
        print(f"[Step 2 - Extrude] Circular edges: {circ_edges}")
        solid_count = result.solids().size()
        print(f"[Step 2 - Extrude] Solid count: {solid_count} (expected 1)")
    
        com = cq.Shape.centerOfMass(result.val())
        print(f"[Step 2 - Extrude] Center of mass: ({com.x:.6f}, {com.y:.6f}, {com.z:.6f})")
    
        # --- Final object verification ---
        TOL = 0.001
        TOL_VOL_REL = 0.01  # 1% relative tolerance for volume
    
        # Bounding box checks
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - length) < TOL, \
            f"X dimension: expected {length}, got {bb.xlen}"
        assert abs(bb.ylen - width) < TOL, \
            f"Y dimension: expected {width}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, \
            f"Z dimension: expected {height}, got {bb.zlen}"
    
        # Volume check: rectangle minus two filleted corners
        # Each corner: removes r^2*(1 - pi/4) area, times height
        actual_vol = result.val().Volume()
        assert actual_vol < rect_vol, \
            f"Volume should be less than full rectangle {rect_vol:.8f}, got {actual_vol:.8f}"
        assert abs(actual_vol - expected_vol) / rect_vol < TOL_VOL_REL, \
            f"Volume mismatch: expected ~{expected_vol:.8f}, got {actual_vol:.8f}, " \
            f"rel_err={abs(actual_vol - expected_vol)/rect_vol:.4f}"
    
        # Face count: 6 faces
        assert result.faces().size() == 6, \
            f"Expected 6 faces, got {result.faces().size()}"
    
        # Cylindrical faces: 1 (merged semicircular end from two quarter-circle fillets)
        assert result.faces("%Cylinder").size() == 1, \
            f"Expected 1 cylindrical face, got {result.faces('%Cylinder').size()}"
    
        # Exactly 1 solid
        assert result.solids().size() == 1, \
            f"Expected 1 solid, got {result.solids().size()}"
    
        # Center of mass X should be ~0 (symmetric about X=0)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, \
            f"Center of mass X should be ~0 (symmetric), got {com.x}"
    
        # Center of mass Z should be ~height/2
        assert abs(com.z - height / 2) < TOL, \
            f"Center of mass Z should be ~{height/2:.6f}, got {com.z:.6f}"
    
        # Y bounds check
        assert abs(bb.ymin - (-half_w)) < TOL, \
            f"Y min should be {-half_w:.6f}, got {bb.ymin:.6f}"
        assert abs(bb.ymax - half_w) < TOL, \
            f"Y max should be {half_w:.6f}, got {bb.ymax:.6f}"
    
        # The flat short end should be at Y = -half_w
        # Verify a point on the flat end is on the surface
        flat_end_point = cq.Vector(0, -half_w, height / 2)
        assert result.val().isInside(cq.Vector(0, -half_w + 0.001, height / 2)), \
            f"Point just inside flat end should be inside solid"
    
        print("[Final] All assertions PASSED")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00997681/gpt_generated.stl')
