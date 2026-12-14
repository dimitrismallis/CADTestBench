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
        base_radius = 20.0          # mm
        base_height = 10.0          # mm
    
        hole_d = 3.0                # mm
        hole_r = hole_d / 2.0
        pattern_square = 24.0       # mm (center-to-center square size)
    
        # --- Step 1: Base circle, extrude to a cylinder ---
        result = cq.Workplane("XY").circle(base_radius).extrude(base_height)
    
        # --- Step 2: Four through-holes on a square pattern ---
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .rect(pattern_square, pattern_square, forConstruction=True)
            .vertices()
            .hole(hole_d)
        )
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box checks
        exp_x = 2 * base_radius
        exp_y = 2 * base_radius
        exp_z = base_height
        assert abs(bb.xlen - exp_x) < TOL, f"Overall X length: expected {exp_x}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y) < TOL, f"Overall Y length: expected {exp_y}, got {bb.ylen}"
        assert abs(bb.zlen - exp_z) < TOL, f"Overall Z length: expected {exp_z}, got {bb.zlen}"
    
        # Centering / symmetry checks
        c = solid.Center()
        assert abs(c.x) < TOL, f"Center X: expected 0, got {c.x}"
        assert abs(c.y) < TOL, f"Center Y: expected 0, got {c.y}"
        assert abs(c.z - base_height / 2) < TOL, f"Center Z: expected {base_height/2}, got {c.z}"
    
        # Feature counts:
        # outer cylinder + 4 through-holes = 5 cylindrical faces
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces == 5, f"Cylindrical faces: expected 5 (1 outer + 4 holes), got {cyl_faces}"
    
        # Planar faces: top and bottom
        plane_faces = result.faces("%PLANE").size()
        assert plane_faces == 2, f"Planar faces: expected 2 (top and bottom), got {plane_faces}"
    
        # Hole validation (robust):
        # For each hole, pick a point slightly outside the hole radius (still within the base),
        # then cast a line along +X to ensure we intersect the hole's cylindrical wall at least once.
        hole_centers_xy = [
            ( pattern_square/2,  pattern_square/2),
            (-pattern_square/2,  pattern_square/2),
            ( pattern_square/2, -pattern_square/2),
            (-pattern_square/2, -pattern_square/2),
        ]
        z_mid = base_height / 2
        eps = 0.25  # mm offset beyond hole radius to start in material
        for i, (hx, hy) in enumerate(hole_centers_xy):
            # start point in solid material, just to the +Y side of hole center
            p = (hx, hy + hole_r + eps, z_mid)
            assert solid.isInside(p, tolerance=1e-6), f"Hole {i}: expected test point to be inside solid, got outside at {p}"
    
            faces_hit = solid.facesIntersectedByLine(point=p, axis=(1, 0, 0))
            # Expect at least 1 intersected face (the hole cylinder wall) along the line
            assert len(faces_hit) >= 1, f"Hole {i}: expected line to intersect >=1 face, got {len(faces_hit)}"
    
        # Volume check (cylinder minus 4 through-hole cylinders)
        base_vol = math.pi * (base_radius ** 2) * base_height
        holes_vol = 4 * (math.pi * (hole_r ** 2) * base_height)
        exp_vol = base_vol - holes_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - exp_vol) / exp_vol < 0.01, (
            f"Volume: expected {exp_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Containment sanity checks:
        assert solid.isInside((0, 0, z_mid), tolerance=1e-6), "Containment: expected center point to be inside solid"
        assert not solid.isInside((pattern_square/2, pattern_square/2, z_mid), tolerance=1e-6), (
            "Containment: expected hole center point to be outside (void)"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00034243/gpt_generated.stl')
