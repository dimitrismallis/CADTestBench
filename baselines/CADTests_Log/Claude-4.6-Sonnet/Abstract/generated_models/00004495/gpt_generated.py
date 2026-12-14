import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        outer_radius = 20.0   # mm
        inner_radius = 14.0   # mm
        height       = 40.0   # mm
    
        # --- Step 1: Create the outer solid cylinder ---
        outer = cq.Workplane("XY").cylinder(height, outer_radius)
    
        # --- Debug: Step 1 ---
        bb = outer.val().BoundingBox()
        vol = outer.val().Volume()
        expected_vol = math.pi * outer_radius**2 * height
        face_count = outer.faces().size()
        print(f"[Step 1 - Outer Cylinder] BoundingBox: x={bb.xlen:.3f}, y={bb.ylen:.3f}, z={bb.zlen:.3f}")
        print(f"[Step 1 - Outer Cylinder] Expected BBox: x={2*outer_radius:.1f}, y={2*outer_radius:.1f}, z={height:.1f}")
        print(f"[Step 1 - Outer Cylinder] Volume: {vol:.3f}, Expected: {expected_vol:.3f}")
        print(f"[Step 1 - Outer Cylinder] Face count: {face_count} (expected 3: top, bottom, curved)")
        print(f"[Step 1 - Outer Cylinder] BBox {'PASS' if abs(bb.xlen - 2*outer_radius) < 0.01 and abs(bb.ylen - 2*outer_radius) < 0.01 and abs(bb.zlen - height) < 0.01 else 'MISMATCH'}")
        print(f"[Step 1 - Outer Cylinder] Volume {'PASS' if abs(vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
        print(f"[Step 1 - Outer Cylinder] Faces {'PASS' if face_count == 3 else 'MISMATCH'}")
    
        # --- Step 2: Cut the inner bore to make it hollow ---
        hollow = outer.faces(">Z").workplane().circle(inner_radius).cutThruAll()
    
        # --- Debug: Step 2 ---
        bb2 = hollow.val().BoundingBox()
        vol2 = hollow.val().Volume()
        expected_vol2 = math.pi * (outer_radius**2 - inner_radius**2) * height
        face_count2 = hollow.faces().size()
        cyl_faces = hollow.faces("%Cylinder").size()
        plane_faces = hollow.faces("%Plane").size()
        print(f"\n[Step 2 - Hollow Cylinder] BoundingBox: x={bb2.xlen:.3f}, y={bb2.ylen:.3f}, z={bb2.zlen:.3f}")
        print(f"[Step 2 - Hollow Cylinder] Expected BBox: x={2*outer_radius:.1f}, y={2*outer_radius:.1f}, z={height:.1f}")
        print(f"[Step 2 - Hollow Cylinder] Volume: {vol2:.3f}, Expected: {expected_vol2:.3f}")
        print(f"[Step 2 - Hollow Cylinder] Total faces: {face_count2} (expected 4)")
        print(f"[Step 2 - Hollow Cylinder] Cylindrical faces: {cyl_faces} (expected 2: outer + inner)")
        print(f"[Step 2 - Hollow Cylinder] Planar faces: {plane_faces} (expected 2: top + bottom annuli)")
        print(f"[Step 2 - Hollow Cylinder] BBox {'PASS' if abs(bb2.xlen - 2*outer_radius) < 0.01 and abs(bb2.ylen - 2*outer_radius) < 0.01 and abs(bb2.zlen - height) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Hollow Cylinder] Volume {'PASS' if abs(vol2 - expected_vol2) / expected_vol2 < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Hollow Cylinder] Faces {'PASS' if face_count2 == 4 else 'MISMATCH'}")
    
        # --- Step 3: Verify center of mass is at origin (symmetric shape) ---
        com = cq.Shape.centerOfMass(hollow.val())
        print(f"\n[Step 3 - Center of Mass] CoM: ({com.x:.4f}, {com.y:.4f}, {com.z:.4f})")
        print(f"[Step 3 - Center of Mass] Expected: (0.0, 0.0, 0.0)")
        print(f"[Step 3 - Center of Mass] {'PASS' if abs(com.x) < 0.01 and abs(com.y) < 0.01 and abs(com.z) < 0.01 else 'MISMATCH'}")
    
        # --- Step 4: Verify the bore is truly hollow (point inside bore is outside solid) ---
        bore_point = (0.0, 0.0, 0.0)   # center of the bore, should be outside the solid
        wall_point  = (0.0, (inner_radius + outer_radius) / 2.0, 0.0)  # midwall, should be inside
        is_bore_outside = not hollow.val().isInside(bore_point)
        is_wall_inside  = hollow.val().isInside(wall_point)
        print(f"\n[Step 4 - Hollow Check] Bore center {bore_point} outside solid: {is_bore_outside} (expected True)")
        print(f"[Step 4 - Hollow Check] Wall midpoint {wall_point} inside solid: {is_wall_inside} (expected True)")
        print(f"[Step 4 - Hollow Check] {'PASS' if is_bore_outside and is_wall_inside else 'MISMATCH'}")
    
        # -----------------------------------------------------------------------
        # --- Final object verification ---
        # -----------------------------------------------------------------------
        TOL = 0.01
        bb_f = hollow.val().BoundingBox()
        vol_f = hollow.val().Volume()
        expected_vol_f = math.pi * (outer_radius**2 - inner_radius**2) * height
    
        # Bounding box
        assert abs(bb_f.xlen - 2 * outer_radius) < TOL, \
            f"BBox X: expected {2*outer_radius}, got {bb_f.xlen:.4f}"
        assert abs(bb_f.ylen - 2 * outer_radius) < TOL, \
            f"BBox Y: expected {2*outer_radius}, got {bb_f.ylen:.4f}"
        assert abs(bb_f.zlen - height) < TOL, \
            f"BBox Z: expected {height}, got {bb_f.zlen:.4f}"
    
        # Volume (within 0.5% tolerance for tessellation)
        assert abs(vol_f - expected_vol_f) / expected_vol_f < 0.005, \
            f"Volume: expected {expected_vol_f:.3f}, got {vol_f:.3f}"
    
        # Face counts
        assert hollow.faces().size() == 4, \
            f"Total faces: expected 4, got {hollow.faces().size()}"
        assert hollow.faces("%Cylinder").size() == 2, \
            f"Cylindrical faces: expected 2, got {hollow.faces('%Cylinder').size()}"
        assert hollow.faces("%Plane").size() == 2, \
            f"Planar faces: expected 2, got {hollow.faces('%Plane').size()}"
    
        # Center of mass at geometric center
        com_f = cq.Shape.centerOfMass(hollow.val())
        assert abs(com_f.x) < TOL, f"CoM X: expected 0, got {com_f.x:.4f}"
        assert abs(com_f.y) < TOL, f"CoM Y: expected 0, got {com_f.y:.4f}"
        assert abs(com_f.z) < TOL, f"CoM Z: expected 0, got {com_f.z:.4f}"
    
        # Hollow check: bore center is outside, wall midpoint is inside
        assert not hollow.val().isInside((0.0, 0.0, 0.0)), \
            "Bore center (0,0,0) should be outside the solid (hollow check failed)"
        assert hollow.val().isInside((0.0, (inner_radius + outer_radius) / 2.0, 0.0)), \
            "Wall midpoint should be inside the solid (wall material check failed)"
    
        # Circular edges: 4 circles (top-outer, top-inner, bottom-outer, bottom-inner)
        circ_edges = hollow.edges("%Circle").size()
        assert circ_edges == 4, \
            f"Circular edges: expected 4, got {circ_edges}"
    
        return hollow
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00004495/gpt_generated.stl')
