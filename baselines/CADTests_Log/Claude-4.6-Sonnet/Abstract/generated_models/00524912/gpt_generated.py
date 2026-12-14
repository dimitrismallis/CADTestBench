import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        # Door (larger rectangle) in X-Y plane
        door_width  = 40.0   # X direction
        door_height = 80.0   # Y direction
        door_thick  =  2.0   # Z extrusion (thickness)
    
        # Hinge (smaller rectangle) in Y-Z plane
        # ~half length and width of door: door is 40x80, hinge is 20x40
        hinge_width  = 20.0  # Y direction  (half of door_width=40)
        hinge_height = 40.0  # Z direction  (half of door_height=80)
        hinge_thick  =  3.8  # X extrusion  (~almost twice door_thick=2.0)
    
        # --- Step 1: Build the door panel (larger rectangle) in X-Y plane ---
        # Centered at origin: X:[-20,20], Y:[-40,40], Z:[-1,1]
        door = (
            cq.Workplane("XY")
            .box(door_width, door_height, door_thick)
        )
    
        # --- Debug: Step 1 ---
        bb = door.val().BoundingBox()
        vol = door.val().Volume()
        expected_vol = door_width * door_height * door_thick
        print(f"[Step 1 - Door] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Door] Expected:    x={door_width:.2f}, y={door_height:.2f}, z={door_thick:.2f}")
        print(f"[Step 1 - Door] Volume: {vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 1 - Door] Faces: {door.faces().size()} (expected: 6)")
        print(f"[Step 1 - Door] xmin={bb.xmin:.2f}, xmax={bb.xmax:.2f}")
        print(f"[Step 1 - Door] {'PASS' if abs(bb.xlen - door_width) < 0.01 and abs(bb.ylen - door_height) < 0.01 and abs(bb.zlen - door_thick) < 0.01 else 'MISMATCH: door dimensions wrong'}")
    
        # --- Step 2: Build the hinge panel (smaller rectangle) in Y-Z plane ---
        # Hinge centered at same Y=0, Z=0 as door
        # Extruded in X direction by hinge_thick
        # Connected at +X edge of door (x=20), so hinge spans X:[20, 20+hinge_thick]
        # Center of hinge in X = 20 + hinge_thick/2
        hinge_center_x = door_width / 2.0 + hinge_thick / 2.0  # 20 + 1.9 = 21.9
    
        # Build hinge in YZ plane (box: Y=hinge_width, Z=hinge_height, X=hinge_thick)
        # In YZ workplane: first arg=Y, second arg=Z, third arg=X(depth)
        hinge = (
            cq.Workplane("YZ")
            .box(hinge_width, hinge_height, hinge_thick)
            .translate((hinge_center_x, 0, 0))
        )
    
        # --- Debug: Step 2 ---
        bb2 = hinge.val().BoundingBox()
        vol2 = hinge.val().Volume()
        expected_vol2 = hinge_width * hinge_height * hinge_thick
        print(f"[Step 2 - Hinge] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Hinge] Expected:    x={hinge_thick:.2f}, y={hinge_width:.2f}, z={hinge_height:.2f}")
        print(f"[Step 2 - Hinge] Volume: {vol2:.2f} (expected: {expected_vol2:.2f})")
        print(f"[Step 2 - Hinge] xmin={bb2.xmin:.2f} (expected: {door_width/2:.2f}), xmax={bb2.xmax:.2f} (expected: {door_width/2 + hinge_thick:.2f})")
        print(f"[Step 2 - Hinge] Faces: {hinge.faces().size()} (expected: 6)")
        x_ok = abs(bb2.xlen - hinge_thick) < 0.01
        y_ok = abs(bb2.ylen - hinge_width) < 0.01
        z_ok = abs(bb2.zlen - hinge_height) < 0.01
        xmin_ok = abs(bb2.xmin - door_width / 2) < 0.01
        print(f"[Step 2 - Hinge] {'PASS' if x_ok and y_ok and z_ok and xmin_ok else 'MISMATCH: hinge dimensions or position wrong'}")
    
        # --- Step 3: Combine door and hinge into a proper compound ---
        # Use cq.Compound.makeCompound to combine both solids
        compound_shape = cq.Compound.makeCompound([door.val(), hinge.val()])
        result = cq.Workplane("XY").add(compound_shape)
    
        # --- Debug: Step 3 ---
        bb3 = compound_shape.BoundingBox()
        total_vol = compound_shape.Volume()
        expected_total = door_width * door_height * door_thick + hinge_width * hinge_height * hinge_thick
        print(f"[Step 3 - Combined] Overall BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - Combined] Expected xlen: {door_width + hinge_thick:.2f}")
        print(f"[Step 3 - Combined] xmin={bb3.xmin:.2f} (expected: {-door_width/2:.2f}), xmax={bb3.xmax:.2f} (expected: {door_width/2 + hinge_thick:.2f})")
        print(f"[Step 3 - Combined] Total Volume: {total_vol:.2f} (expected: {expected_total:.2f})")
        print(f"[Step 3 - Combined] ylen={bb3.ylen:.2f} (expected: {door_height:.2f})")
        print(f"[Step 3 - Combined] zlen={bb3.zlen:.2f} (expected: {hinge_height:.2f})")
        print(f"[Step 3 - Combined] {'PASS' if abs(total_vol - expected_total) < 0.5 else 'MISMATCH: volume wrong'}")
    
        # --- Final object verification ---
        TOL = 0.05
    
        # Check door dimensions
        door_bb = door.val().BoundingBox()
        assert abs(door_bb.xlen - door_width)  < TOL, f"Door X: expected {door_width}, got {door_bb.xlen}"
        assert abs(door_bb.ylen - door_height) < TOL, f"Door Y: expected {door_height}, got {door_bb.ylen}"
        assert abs(door_bb.zlen - door_thick)  < TOL, f"Door Z: expected {door_thick}, got {door_bb.zlen}"
    
        # Check hinge dimensions
        hinge_bb = hinge.val().BoundingBox()
        assert abs(hinge_bb.xlen - hinge_thick)  < TOL, f"Hinge X (thickness): expected {hinge_thick}, got {hinge_bb.xlen}"
        assert abs(hinge_bb.ylen - hinge_width)  < TOL, f"Hinge Y (width): expected {hinge_width}, got {hinge_bb.ylen}"
        assert abs(hinge_bb.zlen - hinge_height) < TOL, f"Hinge Z (height): expected {hinge_height}, got {hinge_bb.zlen}"
    
        # Check hinge dimensions are approximately half the door dimensions
        # Door: 40(X) x 80(Y); Hinge: 20(Y) x 40(Z) — each is half of the corresponding door dimension
        assert abs(hinge_bb.ylen - door_width / 2)  < TOL, \
            f"Hinge Y should be ~half door_width ({door_width/2}): got {hinge_bb.ylen}"
        assert abs(hinge_bb.zlen - door_height / 2) < TOL, \
            f"Hinge Z should be ~half door_height ({door_height/2}): got {hinge_bb.zlen}"
    
        # Check hinge extrusion is almost twice door thickness
        ratio = hinge_thick / door_thick
        assert 1.7 < ratio < 2.1, f"Hinge extrusion should be ~2x door thickness: ratio={ratio:.2f}"
    
        # Check hinge connects at door's +X edge (hinge xmin == door xmax)
        assert abs(hinge_bb.xmin - door_bb.xmax) < TOL, \
            f"Hinge xmin should equal door xmax: hinge_xmin={hinge_bb.xmin:.2f}, door_xmax={door_bb.xmax:.2f}"
    
        # Check hinge is centered at same Y as door (both centered at y=0)
        hinge_center_y = (hinge_bb.ymin + hinge_bb.ymax) / 2
        door_center_y  = (door_bb.ymin  + door_bb.ymax)  / 2
        assert abs(hinge_center_y - door_center_y) < TOL, \
            f"Hinge and door should share Y center: hinge={hinge_center_y:.2f}, door={door_center_y:.2f}"
    
        # Check hinge is centered at Z=0 (same as door center in Z)
        hinge_center_z = (hinge_bb.zmin + hinge_bb.zmax) / 2
        assert abs(hinge_center_z) < TOL, f"Hinge Z center should be 0: got {hinge_center_z:.2f}"
    
        # Check door is centered at Z=0
        door_center_z = (door_bb.zmin + door_bb.zmax) / 2
        assert abs(door_center_z) < TOL, f"Door Z center should be 0: got {door_center_z:.2f}"
    
        # Check overall compound bounding box
        assert abs(bb3.xmin - (-door_width / 2)) < TOL, \
            f"Compound xmin: expected {-door_width/2}, got {bb3.xmin}"
        assert abs(bb3.xmax - (door_width / 2 + hinge_thick)) < TOL, \
            f"Compound xmax: expected {door_width/2 + hinge_thick}, got {bb3.xmax}"
        assert abs(bb3.ylen - door_height) < TOL, \
            f"Compound ylen: expected {door_height}, got {bb3.ylen}"
        assert abs(bb3.zlen - hinge_height) < TOL, \
            f"Compound zlen: expected {hinge_height}, got {bb3.zlen}"
    
        # Check total volume
        assert abs(total_vol - expected_total) / expected_total < 0.01, \
            f"Total volume: expected {expected_total:.2f}, got {total_vol:.2f}"
    
        # Check each component has 6 faces
        assert door.faces().size()  == 6, f"Door faces: expected 6, got {door.faces().size()}"
        assert hinge.faces().size() == 6, f"Hinge faces: expected 6, got {hinge.faces().size()}"
    
        print("\n[Final Verification] All assertions PASSED ✓")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00524912/gpt_generated.stl')
