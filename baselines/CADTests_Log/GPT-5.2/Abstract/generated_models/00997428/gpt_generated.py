import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # ----------------------------
        # Parameters (mm)
        # ----------------------------
        outer_radius = 25.0
        bucket_height = 50.0
    
        inner_radius = 20.0
        cavity_depth = 40.0  # must be < bucket_height to leave a bottom
    
        rod_radius = 2.5
        rod_length = 2 * outer_radius + 10.0  # slightly larger than bucket diameter
        rod_z = bucket_height - 8.0           # towards the top
    
        TOL = 1e-2
    
        # ----------------------------
        # Step 1: Outer cylinder (bucket exterior)
        # ----------------------------
        result = cq.Workplane("XY").circle(outer_radius).extrude(bucket_height)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_vol1 = math.pi * outer_radius**2 * bucket_height
        print("[Step 1 - Outer cylinder]")
        print(f"  BoundingBox (x,y,z): ({bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f}) "
              f"expected approx ({2*outer_radius:.2f}, {2*outer_radius:.2f}, {bucket_height:.2f})")
        print(f"  Volume: {s1.Volume():.2f} expected {expected_vol1:.2f}")
        print(f"  Faces: {result.faces().size()} (typical cylinder: 3)")
        print("  " + ("PASS" if (abs(bb1.xlen - 2*outer_radius) < 0.05
                                and abs(bb1.ylen - 2*outer_radius) < 0.05
                                and abs(bb1.zlen - bucket_height) < 0.05) else "MISMATCH: outer cylinder dims"))
    
        # ----------------------------
        # Step 2: Inner cavity (blind cut from the top)
        # ----------------------------
        # Cut down from top by cavity_depth, leaving bottom thickness = bucket_height - cavity_depth
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(inner_radius)
            .cutBlind(-cavity_depth)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        expected_vol2 = expected_vol1 - (math.pi * inner_radius**2 * cavity_depth)
        cyl_faces2 = result.faces("%Cylinder").size()
        print("[Step 2 - Inner cavity cut]")
        print(f"  BoundingBox (x,y,z): ({bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f}) "
              f"expected unchanged approx ({2*outer_radius:.2f}, {2*outer_radius:.2f}, {bucket_height:.2f})")
        print(f"  Volume: {s2.Volume():.2f} expected {expected_vol2:.2f} (outer - cavity)")
        print(f"  Cylindrical faces: {cyl_faces2} (expected >= 2: outer wall + inner cavity wall)")
        print("  " + ("PASS" if (abs(bb2.zlen - bucket_height) < 0.05 and s2.Volume() < s1.Volume()) else "MISMATCH: cut didn't reduce volume or changed height"))
    
        # ----------------------------
        # Step 3: Horizontal rod through sides (union)
        # ----------------------------
        rod = (
            cq.Workplane("XY")
            .workplane(offset=rod_z)
            .cylinder(rod_length, rod_radius, direct=(1, 0, 0))  # along X
        )
        result = result.union(rod)
    
        # --- Debug: Step 3 ---
        s3 = result.val()
        bb3 = s3.BoundingBox()
        expected_xlen_min = rod_length  # since rod likely drives x bounding box
        print("[Step 3 - Add horizontal rod]")
        print(f"  BoundingBox (x,y,z): ({bb3.xlen:.2f}, {bb3.ylen:.2f}, {bb3.zlen:.2f})")
        print(f"  X length: {bb3.xlen:.2f} expected >= {expected_xlen_min:.2f} (rod length)")
        print(f"  Volume: {s3.Volume():.2f} (should be > bucket-with-cavity volume {s2.Volume():.2f})")
        print(f"  Solids in selection: {result.solids().size()} (expected 1 after union)")
        print("  " + ("PASS" if (bb3.xlen + 1e-6 >= expected_xlen_min and result.solids().size() == 1) else "MISMATCH: rod union or length"))
    
        # ----------------------------
        # Final object verification
        # ----------------------------
        final = result
        solid = final.val()
        bb = solid.BoundingBox()
    
        # Overall: should be one solid
        assert final.solids().size() == 1, f"Expected 1 solid, got {final.solids().size()}"
    
        # Bucket height should remain bucket_height
        assert abs(bb.zlen - bucket_height) < 0.05, f"Overall Z: expected {bucket_height}, got {bb.zlen}"
    
        # Y size should still be governed by bucket diameter (rod is along X)
        assert abs(bb.ylen - 2*outer_radius) < 0.10, f"Overall Y: expected ~{2*outer_radius}, got {bb.ylen}"
    
        # X size should be at least the rod length (slightly larger than bucket diameter)
        assert bb.xlen + 1e-6 >= rod_length - 0.10, f"Overall X: expected >= {rod_length}, got {bb.xlen}"
        assert rod_length > 2*outer_radius, f"Rod length should be slightly larger than bucket diameter: rod_length={rod_length}, diameter={2*outer_radius}"
    
        # Cavity should NOT go through: there must still be material at bottom center
        bottom_thickness = bucket_height - cavity_depth
        assert bottom_thickness > 0, f"Bottom thickness must be > 0, got {bottom_thickness}"
        # Point slightly above the very bottom should be inside solid at center (0,0,z)
        test_point = (0, 0, bottom_thickness * 0.5)  # safely within bottom region
        assert solid.isInside(test_point, tolerance=1e-6), f"Expected solid material at bottom center (non-thru cavity). Point {test_point} not inside."
    
        # Point near top center should be hollow (inside cavity): choose z between bottom_thickness+1 and bucket_height-1
        z_in_cavity = bottom_thickness + (cavity_depth * 0.5)
        hollow_point = (0, 0, z_in_cavity)
        assert not solid.isInside(hollow_point, tolerance=1e-6), f"Expected cavity void. Point {hollow_point} is inside solid."
    
        # Volume sanity: bucket-with-cavity + rod (minus small overlap) => should be in a reasonable band
        outer_vol = math.pi * outer_radius**2 * bucket_height
        cavity_vol = math.pi * inner_radius**2 * cavity_depth
        rod_vol = math.pi * rod_radius**2 * rod_length
        # Overlap with bucket walls is uncertain; accept broad but meaningful tolerance band
        expected_upper = outer_vol - cavity_vol + rod_vol
        expected_lower = outer_vol - cavity_vol + 0.30 * rod_vol  # at least 30% of rod adds net volume
        actual_vol = solid.Volume()
        assert expected_lower < actual_vol < expected_upper, (
            f"Volume out of expected band. expected between ({expected_lower:.1f}, {expected_upper:.1f}), got {actual_vol:.1f}"
        )
    
        # Cylindrical faces should include: outer wall, inner cavity wall, rod curved face at least => >= 3
        cyl_faces = final.faces("%Cylinder").size()
        assert cyl_faces >= 3, f"Expected at least 3 cylindrical faces (outer, inner, rod), got {cyl_faces}"
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00997428/gpt_generated.stl')
