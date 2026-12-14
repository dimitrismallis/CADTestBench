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
        outer_diameter = 20.0   # outer diameter of the ring
        inner_diameter = 14.0   # inner diameter (finger hole)
        height = 8.0            # height/thickness of the ring band
        outer_radius = outer_diameter / 2.0   # 10.0
        inner_radius = inner_diameter / 2.0   # 7.0
        wall_thickness = outer_radius - inner_radius  # 3.0
    
        # --- Step 1: Create the outer cylinder ---
        result = cq.Workplane("XY").cylinder(height, outer_radius)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        expected_vol_outer = math.pi * outer_radius**2 * height
        actual_vol = result.val().Volume()
        print(f"[Step 1 - Outer Cylinder] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Outer Cylinder] Expected BBox: x={outer_diameter:.2f}, y={outer_diameter:.2f}, z={height:.2f}")
        print(f"[Step 1 - Outer Cylinder] Volume: {actual_vol:.4f} (expected: {expected_vol_outer:.4f})")
        print(f"[Step 1 - Outer Cylinder] Faces: {result.faces().size()} (expected: 3 for a cylinder)")
        print(f"[Step 1 - Outer Cylinder] {'PASS' if abs(bb.xlen - outer_diameter) < 0.01 and abs(bb.ylen - outer_diameter) < 0.01 and abs(bb.zlen - height) < 0.01 else 'MISMATCH: dimensions wrong'}")
        print(f"[Step 1 - Outer Cylinder] Volume {'PASS' if abs(actual_vol - expected_vol_outer) / expected_vol_outer < 0.01 else 'MISMATCH: volume wrong'}")
    
        # --- Step 2: Cut the inner cylinder to create the ring hole ---
        result = result.faces(">Z").workplane().circle(inner_radius).cutThruAll()
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        expected_vol_ring = math.pi * (outer_radius**2 - inner_radius**2) * height
        actual_vol = result.val().Volume()
        cyl_faces = result.faces("%Cylinder").size()
        planar_faces = result.faces("%Plane").size()
        print(f"[Step 2 - Ring (after inner cut)] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Ring (after inner cut)] Expected BBox: x={outer_diameter:.2f}, y={outer_diameter:.2f}, z={height:.2f}")
        print(f"[Step 2 - Ring (after inner cut)] Volume: {actual_vol:.4f} (expected: {expected_vol_ring:.4f})")
        print(f"[Step 2 - Ring (after inner cut)] Cylindrical faces: {cyl_faces} (expected: 2 - inner and outer)")
        print(f"[Step 2 - Ring (after inner cut)] Planar faces: {planar_faces} (expected: 2 - top and bottom)")
        print(f"[Step 2 - Ring (after inner cut)] Total faces: {result.faces().size()} (expected: 4)")
        print(f"[Step 2 - Ring (after inner cut)] BBox {'PASS' if abs(bb.xlen - outer_diameter) < 0.01 and abs(bb.ylen - outer_diameter) < 0.01 and abs(bb.zlen - height) < 0.01 else 'MISMATCH: dimensions wrong'}")
        print(f"[Step 2 - Ring (after inner cut)] Volume {'PASS' if abs(actual_vol - expected_vol_ring) / expected_vol_ring < 0.01 else 'MISMATCH: volume wrong'}")
    
        # --- Step 3: Add edge fillets for a more realistic ring appearance ---
        # Fillet the top and bottom outer edges and inner edges
        fillet_r = 0.5
        result = result.edges("%Circle").fillet(fillet_r)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        actual_vol = result.val().Volume()
        # After filleting, volume should be slightly less than the ring volume
        print(f"[Step 3 - Filleted Ring] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 3 - Filleted Ring] Volume: {actual_vol:.4f}")
        print(f"[Step 3 - Filleted Ring] Faces: {result.faces().size()}")
        print(f"[Step 3 - Filleted Ring] Cylindrical faces: {result.faces('%Cylinder').size()}")
        # After filleting circular edges, we expect more faces (torus-like fillet faces added)
        print(f"[Step 3 - Filleted Ring] BBox z={'PASS' if abs(bb.zlen - height) < 0.1 else 'MISMATCH: z dimension changed unexpectedly'}")
        print(f"[Step 3 - Filleted Ring] Volume should be less than unfilleted: {'PASS' if actual_vol < math.pi * (outer_radius**2 - inner_radius**2) * height else 'MISMATCH: volume not reduced by fillet'}")
    
        # --- Final object verification ---
        TOL = 0.1  # slightly relaxed due to fillets
    
        bb = result.val().BoundingBox()
        actual_vol = result.val().Volume()
    
        # Bounding box: outer diameter in X and Y, height in Z
        # Fillets reduce the outer diameter slightly and inner diameter slightly
        assert abs(bb.xlen - outer_diameter) < TOL, f"Overall X: expected ~{outer_diameter}, got {bb.xlen}"
        assert abs(bb.ylen - outer_diameter) < TOL, f"Overall Y: expected ~{outer_diameter}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall Z: expected ~{height}, got {bb.zlen}"
    
        # Volume: ring volume minus fillet material
        ring_vol = math.pi * (outer_radius**2 - inner_radius**2) * height
        assert actual_vol < ring_vol, f"Volume should be less than unfilleted ring ({ring_vol:.2f}), got {actual_vol:.2f}"
        assert actual_vol > ring_vol * 0.85, f"Volume too small after fillet: expected > {ring_vol * 0.85:.2f}, got {actual_vol:.2f}"
    
        # Face counts: 2 planar (top/bottom) + 2 cylindrical (inner/outer) + fillet faces
        planar_faces = result.faces("%Plane").size()
        cyl_faces = result.faces("%Cylinder").size()
        assert planar_faces == 2, f"Planar faces: expected 2 (top and bottom), got {planar_faces}"
        assert cyl_faces >= 2, f"Cylindrical faces: expected at least 2 (inner and outer), got {cyl_faces}"
    
        # The ring should have a hole: check that the center is NOT inside the solid
        center_point = (0, 0, 0)
        solid = result.val()
        is_center_inside = solid.isInside(center_point)
        assert not is_center_inside, f"Center of ring should be hollow (not inside solid), but isInside returned {is_center_inside}"
    
        # Check that a point on the ring wall IS inside the solid
        wall_point = ((outer_radius + inner_radius) / 2.0, 0, 0)
        is_wall_inside = solid.isInside(wall_point)
        assert is_wall_inside, f"Point on ring wall {wall_point} should be inside solid, but isInside returned {is_wall_inside}"
    
        # Check symmetry: center of mass should be near origin (x=0, y=0, z=0)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 0.1, f"Center of mass X should be ~0, got {com.x}"
        assert abs(com.y) < 0.1, f"Center of mass Y should be ~0, got {com.y}"
        assert abs(com.z) < 0.1, f"Center of mass Z should be ~0, got {com.z}"
    
        print("\n[Final Verification] All assertions passed!")
        print(f"  Ring: outer_d={outer_diameter}mm, inner_d={inner_diameter}mm, height={height}mm")
        print(f"  Wall thickness: {wall_thickness}mm")
        print(f"  Volume: {actual_vol:.2f} mm³")
        print(f"  Bounding box: {bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f} mm")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00005358/gpt_generated.stl')
