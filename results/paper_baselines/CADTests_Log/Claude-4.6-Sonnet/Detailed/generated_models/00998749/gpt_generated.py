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
        inner_length = 0.721321   # X direction (longer dimension)
        inner_width  = 0.382387   # Y direction
    
        outer_width  = 0.440093   # Y direction outer
        wall_thick   = (outer_width - inner_width) / 2.0  # = 0.028853
        outer_length = inner_length + 2 * wall_thick       # = 0.779027
    
        base_height  = 0.143395   # Z extrusion of base
        wall_height  = 0.131228   # Z extrusion of walls
        fillet_r     = 0.017381   # inner corner fillet radius
        total_height = base_height + wall_height
    
        print(f"[Params] outer_length={outer_length:.6f}, outer_width={outer_width:.6f}")
        print(f"[Params] inner_length={inner_length:.6f}, inner_width={inner_width:.6f}")
        print(f"[Params] wall_thick={wall_thick:.6f}, base_height={base_height:.6f}")
        print(f"[Params] wall_height={wall_height:.6f}, fillet_r={fillet_r:.6f}")
        print(f"[Params] total_height={total_height:.6f}")
    
        # --- Step 1: Base solid ---
        base = (
            cq.Workplane("XY")
            .rect(outer_length, outer_width)
            .extrude(base_height)
        )
    
        # --- Debug: Step 1 ---
        bb = base.val().BoundingBox()
        vol = base.val().Volume()
        expected_vol_base = outer_length * outer_width * base_height
        print(f"[Step 1 - Base] BBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Base] Volume: {vol:.6f}, Expected: {expected_vol_base:.6f}")
        print(f"[Step 1 - Base] Faces: {base.faces().size()} (expected 6)")
        print(f"[Step 1 - Base] {'PASS' if abs(bb.xlen - outer_length) < 0.001 and abs(bb.ylen - outer_width) < 0.001 and abs(bb.zlen - base_height) < 0.001 else 'MISMATCH: base dimensions wrong'}")
    
        # --- Step 2: Walls on top of base using Sketch API ---
        # Outer rect: outer_length x outer_width
        # Inner rect: inner_length x inner_width (subtracted)
        walls = (
            base
            .faces(">Z")
            .workplane()
            .sketch()
            .rect(outer_length, outer_width)
            .rect(inner_length, inner_width, mode="s")
            .reset()
            .finalize()
            .extrude(wall_height, combine=True)
        )
    
        # --- Debug: Step 2 ---
        bb2 = walls.val().BoundingBox()
        vol2 = walls.val().Volume()
        wall_frame_vol = (outer_length * outer_width - inner_length * inner_width) * wall_height
        expected_vol_total = expected_vol_base + wall_frame_vol
        print(f"[Step 2 - Walls] BBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Walls] Expected z: {total_height:.6f}")
        print(f"[Step 2 - Walls] Volume: {vol2:.6f}, Expected: {expected_vol_total:.6f}")
        print(f"[Step 2 - Walls] Faces: {walls.faces().size()}")
        print(f"[Step 2 - Walls] {'PASS' if abs(bb2.zlen - total_height) < 0.001 else 'MISMATCH: wall height wrong'}")
    
        # --- Step 3: Fillet inner vertical edges ---
        # Find vertical edges (|Z) that are at inner corner positions
        outer_x = outer_length / 2.0
        outer_y = outer_width  / 2.0
        inner_x = inner_length / 2.0
        inner_y = inner_width  / 2.0
    
        all_z_edges = walls.edges("|Z").vals()
        print(f"[Step 3 - Fillet prep] Total vertical edges: {len(all_z_edges)}")
    
        inner_edges = []
        for e in all_z_edges:
            c = e.Center()
            is_outer = (abs(abs(c.x) - outer_x) < 0.001 or abs(abs(c.y) - outer_y) < 0.001)
            if not is_outer:
                inner_edges.append(e)
                print(f"  Inner edge center: ({c.x:.5f}, {c.y:.5f}, {c.z:.5f})")
    
        print(f"[Step 3 - Fillet prep] Inner vertical edges found: {len(inner_edges)}")
    
        # Apply fillet using OCP BRepFilletAPI
        from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet
    
        solid_shape = walls.val()
        fillet_maker = BRepFilletAPI_MakeFillet(solid_shape.wrapped)
        for e in inner_edges:
            fillet_maker.Add(fillet_r, e.wrapped)
        fillet_maker.Build()
    
        if fillet_maker.IsDone():
            filleted_solid = cq.Solid(fillet_maker.Shape())
            result = cq.Workplane("XY").newObject([filleted_solid])
            print(f"[Step 3 - Fillet] Fillet applied successfully")
        else:
            print(f"[Step 3 - Fillet] Fillet FAILED, using unfilleted walls")
            result = walls
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        print(f"[Step 3 - After fillet] BBox: x={bb3.xlen:.6f}, y={bb3.ylen:.6f}, z={bb3.zlen:.6f}")
        print(f"[Step 3 - After fillet] Volume: {vol3:.6f}")
        print(f"[Step 3 - After fillet] Faces: {result.faces().size()}")
        print(f"[Step 3 - After fillet] {'PASS' if abs(bb3.zlen - total_height) < 0.001 else 'MISMATCH: height wrong after fillet'}")
    
        # --- Step 4: Translate to final position ---
        # Translation: (length/2 - 0.030417, width/2 - 0.030417 + 0.001564, height/2)
        # The box currently spans: x=[-outer_length/2, outer_length/2], y=[-outer_width/2, outer_width/2], z=[0, total_height]
        # After translation, center it at the specified coordinates
        tx = outer_length / 2.0 - 0.030417
        ty = outer_width  / 2.0 - 0.030417 + 0.001564
        tz = total_height / 2.0
    
        print(f"[Step 4 - Translate] tx={tx:.6f}, ty={ty:.6f}, tz={tz:.6f}")
    
        result = result.translate((tx, ty, tz))
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        vol4 = result.val().Volume()
        print(f"[Step 4 - Translated] BBox: xmin={bb4.xmin:.5f}, xmax={bb4.xmax:.5f}")
        print(f"[Step 4 - Translated] BBox: ymin={bb4.ymin:.5f}, ymax={bb4.ymax:.5f}")
        print(f"[Step 4 - Translated] BBox: zmin={bb4.zmin:.5f}, zmax={bb4.zmax:.5f}")
        print(f"[Step 4 - Translated] xlen={bb4.xlen:.6f}, ylen={bb4.ylen:.6f}, zlen={bb4.zlen:.6f}")
        print(f"[Step 4 - Translated] Volume: {vol4:.6f}")
        print(f"[Step 4 - Translated] {'PASS' if abs(vol4 - vol3) < 0.0001 else 'MISMATCH: volume changed after translate'}")
    
        # --- Final object verification ---
        TOL = 0.005
    
        # Bounding box dimensions unchanged by translation
        assert abs(bb4.xlen - outer_length) < TOL, \
            f"X dim: expected {outer_length:.5f}, got {bb4.xlen:.5f}"
        assert abs(bb4.ylen - outer_width) < TOL, \
            f"Y dim: expected {outer_width:.5f}, got {bb4.ylen:.5f}"
        assert abs(bb4.zlen - total_height) < TOL, \
            f"Z dim: expected {total_height:.5f}, got {bb4.zlen:.5f}"
    
        # Volume check: fillet removes tiny amount, allow 2% tolerance
        assert abs(vol4 - expected_vol_total) / expected_vol_total < 0.02, \
            f"Volume: expected ~{expected_vol_total:.5f}, got {vol4:.5f}"
    
        # Check open box: cavity point should NOT be inside solid
        # After translation, box center is at (tx, ty, tz + total_height/2)
        # Cavity is at center x=tx, y=ty, z above base
        cavity_z = bb4.zmin + base_height + wall_height * 0.5
        cavity_pt = (tx, ty, cavity_z)
    
        # Point inside wall material (near outer edge, above base)
        wall_pt_x = bb4.xmin + wall_thick * 0.5
        wall_pt = (wall_pt_x, ty, cavity_z)
    
        # Get the solid for isInside check
        solid_val = result.solids().val()
        print(f"[Final] Solid type: {type(solid_val)}")
        print(f"[Final] Cavity point: {cavity_pt}")
        print(f"[Final] Wall point: {wall_pt}")
    
        cavity_inside = solid_val.isInside(cavity_pt)
        wall_inside   = solid_val.isInside(wall_pt)
        print(f"[Final] Cavity point isInside: {cavity_inside} (expected False)")
        print(f"[Final] Wall point isInside:   {wall_inside} (expected True)")
    
        assert not cavity_inside, \
            f"Cavity point {cavity_pt} should NOT be inside solid (open box)"
        assert wall_inside, \
            f"Wall point {wall_pt} should be inside solid"
    
        # Check that inner fillet edges exist (cylindrical faces from fillet)
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Final] Cylindrical faces (from fillets): {cyl_faces} (expected 4)")
        assert cyl_faces == 4, \
            f"Expected 4 cylindrical fillet faces, got {cyl_faces}"
    
        print("[Final] All assertions PASSED")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00998749/gpt_generated.stl')
