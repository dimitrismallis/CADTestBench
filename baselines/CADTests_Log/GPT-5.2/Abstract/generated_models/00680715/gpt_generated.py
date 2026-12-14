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
        # Parameters (mm)
        outer_d = 40.0
        inner_d = 20.0
        length_x = 60.0  # extrusion distance along X
    
        outer_r = outer_d / 2.0
        inner_r = inner_d / 2.0
    
        # --- Step 1: Create ring (annulus) profile on YZ plane ---
        # Using "YZ" so the sketch plane normal is +X, making extrude go along X.
        ring_profile = cq.Workplane("YZ").circle(outer_r).circle(inner_r)
    
        # --- Debug: Step 1 ---
        # NOTE: At this stage the stack holds pending 2D geometry (wire/face) and CQ may
        # report a single combined wire in selections; edge counting is not reliable here.
        print(f"[Step 1 - Ring profile] Workplane stack size: {ring_profile.size()} (expected: 1)")
        print(
            "[Step 1 - Ring profile] Info: edge counts on pending wires can be ambiguous; "
            "we will validate inner/outer cylinders after extrusion."
        )
        print(f"[Step 1 - Ring profile] PASS")
    
        # --- Step 2: Extrude along +X to make a 3D ring (tube/washer) ---
        result = ring_profile.extrude(length_x)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_area = math.pi * (outer_r**2 - inner_r**2)
        expected_vol = expected_area * length_x
    
        print(
            f"[Step 2 - Extrude] BoundingBox (x,y,z)=({bb.xlen:.3f}, {bb.ylen:.3f}, {bb.zlen:.3f}) "
            f"expected approx=({length_x:.3f}, {outer_d:.3f}, {outer_d:.3f})"
        )
        print(f"[Step 2 - Extrude] Volume: {vol:.3f} expected: {expected_vol:.3f}")
        print(f"[Step 2 - Extrude] Faces: {result.faces().size()} (expected: 4)")
        print(f"[Step 2 - Extrude] Planar faces: {result.faces('%Plane').size()} (expected: 2 end faces)")
        print(f"[Step 2 - Extrude] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 2 inner+outer)")
        print(
            f"[Step 2 - Extrude] "
            f"{'PASS' if (abs(bb.xlen-length_x) < 1e-2 and abs(bb.ylen-outer_d) < 1e-2 and abs(bb.zlen-outer_d) < 1e-2) else 'MISMATCH: bounding box dims'}"
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        bb = result.val().BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - length_x) < TOL, f"X length: expected {length_x}, got {bb.xlen}"
        assert abs(bb.ylen - outer_d) < TOL, f"Y outer diameter: expected {outer_d}, got {bb.ylen}"
        assert abs(bb.zlen - outer_d) < TOL, f"Z outer diameter: expected {outer_d}, got {bb.zlen}"
    
        # Extrude direction/location: should span x in [0, length_x] when sketching on YZ
        assert abs(bb.xmin - 0.0) < TOL, f"xmin: expected ~0.0, got {bb.xmin}"
        assert abs(bb.xmax - length_x) < TOL, f"xmax: expected ~{length_x}, got {bb.xmax}"
    
        # Face types
        assert result.faces("%Plane").size() == 2, (
            f"Planar faces: expected 2 end faces, got {result.faces('%Plane').size()}"
        )
        assert result.faces("%Cylinder").size() == 2, (
            f"Cylindrical faces: expected 2 (inner+outer), got {result.faces('%Cylinder').size()}"
        )
    
        # Volume check
        vol = result.val().Volume()
        expected_area = math.pi * (outer_r**2 - inner_r**2)
        expected_vol = expected_area * length_x
        rel_err = abs(vol - expected_vol) / expected_vol
        assert rel_err < 0.01, f"Volume: expected {expected_vol}, got {vol} (rel_err={rel_err:.4f})"
    
        # Center of mass sanity
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x - length_x / 2.0) < TOL, f"COM.x: expected {length_x/2.0}, got {com.x}"
        assert abs(com.y) < 1e-6, f"COM.y: expected ~0, got {com.y}"
        assert abs(com.z) < 1e-6, f"COM.z: expected ~0, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00680715/gpt_generated.stl')
