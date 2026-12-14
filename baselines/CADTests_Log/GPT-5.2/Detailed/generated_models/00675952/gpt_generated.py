import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given) ---
        base_len = 1.49593
        top_len = 0.910569
        trap_h = 0.382114
        x_shift = 0.026423
        width = 0.589754  # extrusion thickness
    
        TOL = 1e-4
    
        # Derived half-lengths
        hb = base_len / 2.0
        ht = top_len / 2.0
        hy = trap_h / 2.0
    
        # Trapezoid vertices (counter-clockwise), centered on origin then shifted in X
        p1 = (-hb + x_shift, -hy)
        p2 = ( hb + x_shift, -hy)
        p3 = ( ht + x_shift,  hy)
        p4 = (-ht + x_shift,  hy)
    
        def make_profile() -> cq.Workplane:
            return (
                cq.Workplane("XY")
                .moveTo(*p1)
                .lineTo(*p2)
                .lineTo(*p3)
                .lineTo(*p4)
                .close()
            )
    
        # --- Step 1: Create trapezoid profile and inspect using thin extrude ---
        thin_h = 0.001
        temp = make_profile().extrude(thin_h)
    
        # --- Debug: Step 1 ---
        bb1 = temp.val().BoundingBox()
        expected_x = base_len
        expected_y = trap_h
        print(f"[Step 1 - Trapezoid profile (via thin extrude)] BoundingBox: x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f}")
        print(f"[Step 1 - Trapezoid profile] Expected (approx): x={expected_x:.6f}, y={expected_y:.6f}, z={thin_h:.6f}")
        print(f"[Step 1 - Trapezoid profile] Faces: {temp.faces().size()} (expected: 6 for a thin prism)")
        c1 = temp.val().Center()
        expected_cz1 = thin_h / 2.0
        print(f"[Step 1 - Trapezoid profile] Center: ({c1.x:.6f}, {c1.y:.6f}, {c1.z:.6f}) (expected x~{x_shift:.6f}, z~{expected_cz1:.6f})")
        pass_step1 = (abs(bb1.xlen - expected_x) < 5e-4) and (abs(bb1.ylen - expected_y) < 5e-4) and (abs(c1.x - x_shift) < 5e-4)
        print(f"[Step 1 - Trapezoid profile] {'PASS' if pass_step1 else 'MISMATCH: profile dims/shift wrong'}")
    
        # --- Step 2: Extrude to width (in +Z) using a fresh profile ---
        extruded = make_profile().extrude(width)
    
        # --- Debug: Step 2 ---
        bb2 = extruded.val().BoundingBox()
        vol2 = extruded.val().Volume()
        trap_area = (base_len + top_len) * 0.5 * trap_h
        expected_vol = trap_area * width
        print(f"[Step 2 - Extrude +Z] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Extrude +Z] Expected: x={base_len:.6f}, y={trap_h:.6f}, z={width:.6f}")
        print(f"[Step 2 - Extrude +Z] Volume: {vol2:.9f}, expected: {expected_vol:.9f}")
        print(f"[Step 2 - Extrude +Z] Faces: {extruded.faces().size()} (expected: 6)")
        c2 = extruded.val().Center()
        print(f"[Step 2 - Extrude +Z] Center: ({c2.x:.6f}, {c2.y:.6f}, {c2.z:.6f}) (expected x~{x_shift:.6f}, z~{width/2:.6f})")
        pass_step2 = (
            abs(bb2.xlen - base_len) < 5e-4
            and abs(bb2.ylen - trap_h) < 5e-4
            and abs(bb2.zlen - width) < 5e-4
            and abs(vol2 - expected_vol) / expected_vol < 1e-3
        )
        print(f"[Step 2 - Extrude +Z] {'PASS' if pass_step2 else 'MISMATCH: extrusion dims/volume wrong'}")
    
        # --- Step 3: Center the prism about Z=0 by translating down width/2 ---
        result = extruded.translate((0, 0, -width / 2.0))
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        c3 = result.val().Center()
        print(f"[Step 3 - Center in Z] BoundingBox: x={bb3.xlen:.6f}, y={bb3.ylen:.6f}, z={bb3.zlen:.6f}")
        print(f"[Step 3 - Center in Z] Z-range: zmin={bb3.zmin:.6f}, zmax={bb3.zmax:.6f} (expected ~{-width/2:.6f} to {width/2:.6f})")
        print(f"[Step 3 - Center in Z] Center: ({c3.x:.6f}, {c3.y:.6f}, {c3.z:.6f}) (expected x~{x_shift:.6f}, y~0, z~0)")
        print(f"[Step 3 - Center in Z] Volume: {vol3:.9f} (expected unchanged: {expected_vol:.9f})")
        pass_step3 = (
            abs(c3.z - 0.0) < 5e-4
            and abs(bb3.zmin + width/2.0) < 5e-4
            and abs(bb3.zmax - width/2.0) < 5e-4
        )
        print(f"[Step 3 - Center in Z] {'PASS' if pass_step3 else 'MISMATCH: Z-centering wrong'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - base_len) < TOL, f"Overall X length: expected {base_len}, got {bb.xlen}"
        assert abs(bb.ylen - trap_h) < TOL, f"Overall Y length: expected {trap_h}, got {bb.ylen}"
        assert abs(bb.zlen - width) < TOL, f"Overall Z length: expected {width}, got {bb.zlen}"
    
        # Z centering: symmetric about 0
        assert abs(bb.zmin + width/2.0) < TOL, f"Z min: expected {-width/2.0}, got {bb.zmin}"
        assert abs(bb.zmax - width/2.0) < TOL, f"Z max: expected {width/2.0}, got {bb.zmax}"
    
        # Center shift check (note: centroid of an isosceles trapezoid is not at y=0 if top/bottom lengths differ,
        # so we only strictly enforce X shift and Z centering; Y will be verified by bbox symmetry instead.)
        ctr = solid.Center()
        assert abs(ctr.x - x_shift) < TOL, f"Center X: expected {x_shift}, got {ctr.x}"
        assert abs(ctr.z - 0.0) < TOL, f"Center Z: expected 0, got {ctr.z}"
    
        # Bounding box should be symmetric in Y about 0 given our construction uses +/- hy
        assert abs(bb.ymin + trap_h/2.0) < TOL, f"Y min: expected {-trap_h/2.0}, got {bb.ymin}"
        assert abs(bb.ymax - trap_h/2.0) < TOL, f"Y max: expected {trap_h/2.0}, got {bb.ymax}"
    
        # Volume check vs trapezoid area * width
        expected_volume = ((base_len + top_len) * 0.5 * trap_h) * width
        actual_volume = solid.Volume()
        assert abs(actual_volume - expected_volume) / expected_volume < 1e-3, (
            f"Volume: expected {expected_volume}, got {actual_volume}"
        )
    
        # Face/solid sanity
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 6, f"Total faces: expected 6, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 6, f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00675952/gpt_generated.stl')
