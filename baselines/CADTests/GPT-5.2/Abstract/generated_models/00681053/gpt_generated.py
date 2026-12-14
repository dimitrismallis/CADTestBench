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
        cover_width = 80.0
        cover_height = 60.0
        cover_thk = 4.0          # total thickness along hinge axis (Y)
        included_angle = 150.0   # obtuse
    
        assert 90.0 < included_angle < 180.0
        theta = math.radians(included_angle)
        c = math.cos(theta)
        s = math.sin(theta)
    
        # Note: extrude(distance, both=True) extrudes "distance" in BOTH directions,
        # resulting in total thickness = 2*distance. So use cover_thk/2.
        half_extrude = cover_thk / 2.0
    
        # --- Step 1: Left cover: XZ rectangle extruded symmetrically along Y ---
        left = (
            cq.Workplane("XZ")
            .rect(cover_width, cover_height, centered=(False, True))
            .extrude(half_extrude, both=True)
        )
    
        # --- Step 2: Right cover: same, then rotate about Y hinge axis through origin ---
        right = (
            cq.Workplane("XZ")
            .rect(cover_width, cover_height, centered=(False, True))
            .extrude(half_extrude, both=True)
            .rotate((0, 0, 0), (0, 1, 0), -included_angle)
        )
    
        # --- Step 3: Union into single solid ---
        result = left.union(right)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Y extent should equal total thickness
        assert abs(bb.ylen - cover_thk) < TOL, f"Y len: expected {cover_thk}, got {bb.ylen}"
        assert abs(bb.ymin - (-cover_thk / 2.0)) < TOL, f"Y min: expected {-cover_thk/2.0}, got {bb.ymin}"
        assert abs(bb.ymax - (cover_thk / 2.0)) < TOL, f"Y max: expected {cover_thk/2.0}, got {bb.ymax}"
    
        # Expected X/Z bounds using corner transform for rotated cover, union with unrotated cover
        corners = [
            (0.0, -cover_height / 2.0),
            (0.0,  cover_height / 2.0),
            (cover_width, -cover_height / 2.0),
            (cover_width,  cover_height / 2.0),
        ]
        rot_x = [x * c + z * s for (x, z) in corners]
        rot_z = [-x * s + z * c for (x, z) in corners]
    
        expected_xmin = min(0.0, min(rot_x))
        expected_xmax = max(cover_width, max(rot_x))
        expected_zmin = min(-cover_height / 2.0, min(rot_z))
        expected_zmax = max(cover_height / 2.0, max(rot_z))
    
        assert abs(bb.xmin - expected_xmin) < 0.05, f"X min: expected {expected_xmin:.3f}, got {bb.xmin:.3f}"
        assert abs(bb.xmax - expected_xmax) < 0.05, f"X max: expected {expected_xmax:.3f}, got {bb.xmax:.3f}"
        assert abs(bb.zmin - expected_zmin) < 0.05, f"Z min: expected {expected_zmin:.3f}, got {bb.zmin:.3f}"
        assert abs(bb.zmax - expected_zmax) < 0.05, f"Z max: expected {expected_zmax:.3f}, got {bb.zmax:.3f}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume: two covers; meet along an edge (zero-volume intersection)
        expected_vol = 2.0 * cover_width * cover_height * cover_thk
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # All faces planar; expect 12 planar faces (6 per cover) since union along edge shouldn't remove faces
        planar = result.faces("%Plane").size()
        total_faces = result.faces().size()
        assert planar == total_faces, f"Planar faces: expected all planar; planar={planar}, total={total_faces}"
        assert planar == 12, f"Planar faces: expected 12, got {planar}"
    
        # Containment sanity points
        inside_left = (cover_width * 0.5, 0.0, 0.0)
        assert solid.isInside(inside_left, tolerance=1e-6), f"Containment: expected {inside_left} inside"
    
        # Rotate that point to get a point inside right cover
        px, pz = cover_width * 0.5, 0.0
        x2 = px * math.cos(-theta) + pz * math.sin(-theta)
        z2 = -px * math.sin(-theta) + pz * math.cos(-theta)
        inside_right = (x2, 0.0, z2)
        assert solid.isInside(inside_right, tolerance=1e-6), f"Containment: expected {inside_right} inside"
    
        outside_pt = (expected_xmin - 5.0, 0.0, expected_zmin - 5.0)
        assert not solid.isInside(outside_pt, tolerance=1e-6), f"Containment: expected {outside_pt} outside"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00681053/gpt_generated.stl')
