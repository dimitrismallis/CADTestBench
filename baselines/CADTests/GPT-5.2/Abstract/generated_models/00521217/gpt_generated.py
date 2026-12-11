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
        # --- Parameters (mm) ---
        D1 = 100.0   # diameter of large cylinder
        H1 = 20.0    # height of large cylinder
    
        # Smaller cylinder: half diameter, five times the length
        D2 = D1 / 2.0
        H2 = 5.0 * H1
    
        R1 = D1 / 2.0
        R2 = D2 / 2.0
    
        # --- Step 1: Large cylinder (main body) ---
        main = cq.Workplane("XY").cylinder(H1, R1)
    
        # --- Step 2: Smaller, longer cylinder attached to the bottom of the main cylinder ---
        z2 = -H1 / 2.0 - H2 / 2.0
        lower = cq.Workplane("XY").cylinder(H2, R2).translate((0, 0, z2))
    
        # --- Step 3: Union into final solid ---
        result = main.union(lower)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions (X/Y governed by large cylinder)
        assert abs(bb.xlen - D1) < TOL, f"Overall X: expected {D1}, got {bb.xlen}"
        assert abs(bb.ylen - D1) < TOL, f"Overall Y: expected {D1}, got {bb.ylen}"
    
        # Z length should be H1 + H2 (touching at a plane, no volume overlap)
        expected_zlen = H1 + H2
        assert abs(bb.zlen - expected_zlen) < TOL, f"Overall Z: expected {expected_zlen}, got {bb.zlen}"
    
        # Z extents: top at +H1/2, bottom at -(H1/2 + H2)
        expected_zmax = H1 / 2.0
        expected_zmin = -(H1 / 2.0 + H2)
        assert abs(bb.zmax - expected_zmax) < TOL, f"Z max: expected {expected_zmax}, got {bb.zmax}"
        assert abs(bb.zmin - expected_zmin) < TOL, f"Z min: expected {expected_zmin}, got {bb.zmin}"
    
        # Coaxial in X/Y
        assert abs((bb.xmin + bb.xmax) / 2.0) < TOL, (
            f"BB center X: expected 0, got {(bb.xmin + bb.xmax) / 2.0}"
        )
        assert abs((bb.ymin + bb.ymax) / 2.0) < TOL, (
            f"BB center Y: expected 0, got {(bb.ymin + bb.ymax) / 2.0}"
        )
    
        # Volume should be sum of the two cylinder volumes (shared face has zero volume)
        expected_vol = math.pi * (R1**2) * H1 + math.pi * (R2**2) * H2
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol:.6f}, got {actual_vol:.6f}"
        )
    
        # One solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Faces: 2 cylindrical faces (one per cylinder)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2, got {cyl_faces}"
    
        # Planar faces: top of main, bottom of lower, and ONE annular step face at the junction => 3
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 3, f"Planar faces: expected 3, got {plane_faces}"
    
        # Junction plane presence: there should be exactly one planar face at z = -H1/2
        z_junction = -H1 / 2.0
        junction_faces = [
            f for f in result.faces("%Plane").vals()
            if abs(f.CenterOfBoundBox().z - z_junction) < TOL
        ]
        assert len(junction_faces) == 1, (
            f"Junction planar faces at z={z_junction}: expected 1, got {len(junction_faces)}"
        )
    
        # Containment checks
        assert solid.isInside((0, 0, H1/2.0 - 1.0), tolerance=1e-6), (
            "Containment: expected point inside main cylinder near top, but it was outside"
        )
        assert solid.isInside((0, 0, expected_zmin + 1.0), tolerance=1e-6), (
            "Containment: expected point inside lower cylinder near bottom, but it was outside"
        )
        assert not solid.isInside((R1 + 1.0, 0, 0), tolerance=1e-6), (
            "Containment: expected point outside beyond large radius, but it was inside"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00521217/gpt_generated.stl')
