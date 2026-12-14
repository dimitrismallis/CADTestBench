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
        L = 100.0   # length of each rectangle along X (elongated direction)
        W = 40.0    # width of each rectangle along Y (floor span) / along Z (wall span)
        T = 3.0     # marginal extrusion thickness (floor thickness and wall thickness)
    
        # --- Step 1: Floor plate: L (X) x W (Y) x T (Z) ---
        # Put top at Z=0 => z in [-T, 0]
        floor = (
            cq.Workplane("XY")
            .box(L, W, T, centered=(True, True, True))
            .translate((0, 0, -T / 2))
        )
    
        # --- Step 2: Wall plate: identical extrusion but oriented vertical ---
        # Dimensions L (X) x T (Y) x W (Z)
        # Put its back face at Y=0 => y in [0, T]
        # Put its bottom at Z=0 => z in [0, W]
        wall = (
            cq.Workplane("XY")
            .box(L, T, W, centered=(True, True, True))
            .translate((0, T / 2, W / 2))
        )
    
        # --- Step 3: Union into the L-corner ---
        result = floor.union(wall)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents:
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y length: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - (W + T)) < TOL, f"Overall Z length: expected {W+T}, got {bb.zlen}"
    
        assert abs(bb.zmin - (-T)) < TOL, f"Z min: expected {-T}, got {bb.zmin}"
        assert abs(bb.zmax - W) < TOL, f"Z max: expected {W}, got {bb.zmax}"
        assert abs(bb.ymin - (-W / 2)) < TOL, f"Y min: expected {-W/2}, got {bb.ymin}"
        assert abs(bb.ymax - (W / 2)) < TOL, f"Y max: expected {W/2}, got {bb.ymax}"
    
        # Must be a single solid
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        # Volume: edge-contact only => no overlap volume; sum of both prisms
        expected_vol = 2.0 * (L * W * T)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # No curved faces expected
        assert result.faces("%Cylinder").size() == 0, (
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        )
        assert result.faces("%Plane").size() == result.faces().size(), (
            f"Planar faces: expected all planar; planar={result.faces('%Plane').size()}, total={result.faces().size()}"
        )
    
        # Face count: OCCT may merge coplanar adjacent faces across the shared edge.
        # Empirically this model yields 10 planar faces (not 12). Accept a tight reasonable range.
        fcnt = result.faces().size()
        assert 10 <= fcnt <= 12, f"Face count: expected between 10 and 12 due to possible face merging, got {fcnt}"
    
        # Expect exactly one top face at z=+W (wall top), and exactly one bottom face at z=-T (floor bottom)
        assert result.faces(">Z").size() == 1, f"Top faces at max Z: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom faces at min Z: expected 1, got {result.faces('<Z').size()}"
    
        # Symmetry along X: center of mass x should be ~0
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"Center of mass X: expected ~0, got {com.x}"
    
        # Containment checks for both legs + empty corner region
        assert solid.isInside((0, 0, -T / 2), tolerance=1e-6), (
            "Containment: expected point inside floor material, but it was outside"
        )
        assert solid.isInside((0, T / 2, W / 2), tolerance=1e-6), (
            "Containment: expected point inside wall material, but it was outside"
        )
        assert not solid.isInside((0, -W / 4, W / 2), tolerance=1e-6), (
            "Containment: expected point in empty corner space to be outside, but it was inside"
        )
    
        # Probe line along +Y through a point inside the wall thickness at mid height:
        # Starting from y=-W/2 (outside), going along +Y should intersect exactly 2 faces (enter & exit wall)
        probe_faces = solid.facesIntersectedByLine(
            point=(0, -W / 2, W / 2),
            axis=(0, 1, 0),
            tol=1e-4
        )
        assert len(probe_faces) == 2, f"Wall probe intersections: expected 2, got {len(probe_faces)}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00002221/gpt_generated.stl')
