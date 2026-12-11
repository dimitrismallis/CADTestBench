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
        main_length = 0.982759   # X dimension
        main_width  = 0.124138   # Y dimension
        cut_length  = 0.444828   # X dimension of each corner cut
        extrude_h   = 0.827586   # Z extrusion height
        translate_z = 0.077586   # Z translation offset
    
        # The two cuts remove the left and right portions, leaving a center bridge
        # Center bridge length = main_length - 2 * cut_length
        bridge_length = main_length - 2 * cut_length
        print(f"[Params] main_length={main_length}, main_width={main_width}")
        print(f"[Params] cut_length={cut_length}, bridge_length={bridge_length:.6f}")
        print(f"[Params] extrude_h={extrude_h}, translate_z={translate_z}")
    
        # --- Step 1: Build the 2D sketch using Sketch API ---
        # Main rectangle centered at origin: X in [-main_length/2, main_length/2], Y in [-main_width/2, main_width/2]
        # Left cut: X in [-main_length/2, -main_length/2 + cut_length], full Y
        # Right cut: X in [main_length/2 - cut_length, main_length/2], full Y
        #
        # Left cut center X: -main_length/2 + cut_length/2
        # Right cut center X:  main_length/2 - cut_length/2
    
        left_cut_cx  = -main_length/2 + cut_length/2
        right_cut_cx =  main_length/2 - cut_length/2
    
        print(f"[Step 1] left_cut_cx={left_cut_cx:.6f}, right_cut_cx={right_cut_cx:.6f}")
    
        s = (
            cq.Sketch()
            .rect(main_length, main_width)                   # main rectangle
            .push([(left_cut_cx,  0)])
            .rect(cut_length, main_width, mode="s")          # subtract left corner
            .reset()
            .push([(right_cut_cx, 0)])
            .rect(cut_length, main_width, mode="s")          # subtract right corner
            .reset()
        )
    
        # --- Debug: Step 1 ---
        # Use a safe way to inspect the sketch — just note it was built without error
        print(f"[Step 1 - Sketch] Sketch built successfully (main rect minus two corner cuts)")
        print(f"[Step 1 - Sketch] Expected remaining shape: center bridge {bridge_length:.6f} x {main_width:.6f}")
    
        # --- Step 2: Extrude the sketch ---
        result = cq.Workplane("XY").placeSketch(s).extrude(extrude_h)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        # Expected volume: bridge area * height
        bridge_area = bridge_length * main_width
        expected_vol = bridge_area * extrude_h
        face_count = result.faces().size()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 2 - Extrude] Expected BB: x={bridge_length:.6f}, y={main_width:.6f}, z={extrude_h:.6f}")
        print(f"[Step 2 - Extrude] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 2 - Extrude] Face count: {face_count}")
        print(f"[Step 2 - Extrude] BB X {'PASS' if abs(bb.xlen - bridge_length) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] BB Y {'PASS' if abs(bb.ylen - main_width) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] BB Z {'PASS' if abs(bb.zlen - extrude_h) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Volume {'PASS' if abs(vol - expected_vol) / max(expected_vol, 1e-9) < 0.01 else 'MISMATCH'}")
    
        # --- Step 3: Translate to center width and adjust height ---
        # "center it properly with respect to its width" - center in Y (already centered)
        # "adjust its height by 0.077586 units" - translate Z by +0.077586
        # The object after extrusion: Z goes from 0 to extrude_h
        # After translation: Z goes from translate_z to extrude_h + translate_z
        result = result.translate((0, 0, translate_z))
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        print(f"[Step 3 - Translate] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 3 - Translate] Z range: [{bb.zmin:.6f}, {bb.zmax:.6f}]")
        print(f"[Step 3 - Translate] Expected Z range: [{translate_z:.6f}, {translate_z + extrude_h:.6f}]")
        print(f"[Step 3 - Translate] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 3 - Translate] Z min {'PASS' if abs(bb.zmin - translate_z) < 0.001 else 'MISMATCH'}")
        print(f"[Step 3 - Translate] Z max {'PASS' if abs(bb.zmax - (translate_z + extrude_h)) < 0.001 else 'MISMATCH'}")
        y_center = (bb.ymin + bb.ymax) / 2
        x_center = (bb.xmin + bb.xmax) / 2
        print(f"[Step 3 - Translate] X center: {x_center:.6f} (expected 0)")
        print(f"[Step 3 - Translate] Y center: {y_center:.6f} (expected 0)")
        print(f"[Step 3 - Translate] X center {'PASS' if abs(x_center) < 0.001 else 'MISMATCH'}")
        print(f"[Step 3 - Translate] Y center {'PASS' if abs(y_center) < 0.001 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        # Bounding box dimension checks
        assert abs(bb.xlen - bridge_length) < TOL, \
            f"X length: expected {bridge_length:.6f}, got {bb.xlen:.6f}"
        assert abs(bb.ylen - main_width) < TOL, \
            f"Y width: expected {main_width:.6f}, got {bb.ylen:.6f}"
        assert abs(bb.zlen - extrude_h) < TOL, \
            f"Z height: expected {extrude_h:.6f}, got {bb.zlen:.6f}"
    
        # Z position checks
        assert abs(bb.zmin - translate_z) < TOL, \
            f"Z min: expected {translate_z:.6f}, got {bb.zmin:.6f}"
        assert abs(bb.zmax - (translate_z + extrude_h)) < TOL, \
            f"Z max: expected {translate_z + extrude_h:.6f}, got {bb.zmax:.6f}"
    
        # Volume check
        assert abs(vol - expected_vol) / max(expected_vol, 1e-9) < 0.01, \
            f"Volume: expected {expected_vol:.6f}, got {vol:.6f}"
    
        # Y centering: center of bounding box should be at Y=0
        y_center = (bb.ymin + bb.ymax) / 2
        assert abs(y_center) < TOL, \
            f"Y center: expected 0, got {y_center:.6f}"
    
        # X centering: center of bounding box should be at X=0
        x_center = (bb.xmin + bb.xmax) / 2
        assert abs(x_center) < TOL, \
            f"X center: expected 0, got {x_center:.6f}"
    
        # Face count: a simple extruded bridge shape (rectangular cross-section) has 6 faces
        assert face_count == 6, \
            f"Face count: expected 6, got {face_count}"
    
        print("[Final] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00984234/gpt_generated.stl')
