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
        L = 60.0   # base length (X)
        W = 40.0   # base width  (Y)
        H = 8.0    # base extrusion height (Z)
    
        slot_L = L / 2.0  # slot length (X), ~half size
        slot_W = W / 2.0  # slot width  (Y), ~half size
        slot_D = 3.0      # cut depth (Z), smaller than H
    
        # --- Step 1: Base rectangle sketch and slight extrusion to make a block ---
        result = cq.Workplane("XY").rect(L, W).extrude(H)
    
        # --- Step 2: Centered smaller rectangle on top face, negative extrude to form slot/pocket ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(slot_L, slot_W)
            .cutBlind(-slot_D)  # cut downward into the solid
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box should remain the base block size
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y length: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z length: expected {H}, got {bb.zlen}"
    
        # Object should be centered in X/Y, and sit from z=0..H (because extrude from XY plane)
        assert abs((bb.xmin + bb.xmax) / 2.0 - 0.0) < TOL, f"X center: expected 0, got {(bb.xmin + bb.xmax)/2.0}"
        assert abs((bb.ymin + bb.ymax) / 2.0 - 0.0) < TOL, f"Y center: expected 0, got {(bb.ymin + bb.ymax)/2.0}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - H) < TOL, f"Z max: expected {H}, got {bb.zmax}"
    
        # Volume check: base volume minus rectangular pocket volume
        expected_vol = (L * W * H) - (slot_L * slot_W * slot_D)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Face topology:
        # Outer block has 6 planar faces; a rectangular pocket adds 5 planar faces (4 walls + pocket floor).
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 11, f"Planar face count: expected 11, got {plane_faces}"
    
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Pocket depth verification via line intersection centers along Z at the center:
        faces_hit = solid.facesIntersectedByLine((0, 0, -1), (0, 0, 1))
        assert len(faces_hit) >= 2, f"Line intersection at center: expected >=2 faces, got {len(faces_hit)}"
        hit_centers_z = sorted([f.CenterOfBoundBox().z for f in faces_hit])
        assert any(abs(z - (H - slot_D)) < 0.05 for z in hit_centers_z), (
            f"Pocket floor Z: expected near {H-slot_D}, got hit centers z={hit_centers_z}"
        )
    
        # Containment checks:
        # A point in the pocket void (above pocket floor but below top) should be outside the solid.
        assert not solid.isInside((0, 0, H - slot_D / 2.0), tolerance=1e-6), (
            "Pocket void point: expected outside solid, but isInside returned True"
        )
        # A point in material under the pocket floor should be inside the solid.
        assert solid.isInside((0, 0, (H - slot_D) / 2.0), tolerance=1e-6), (
            "Material point under pocket: expected inside solid, but isInside returned False"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00997580/gpt_generated.stl')
