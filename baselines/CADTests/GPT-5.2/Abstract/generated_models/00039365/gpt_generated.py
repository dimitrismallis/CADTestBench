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
        base = 80.0
        height = 50.0
        slant = 20.0
        thickness = 20.0
    
        square_side = 30.0
        TOL = 0.01
    
        # --- Step 1: Sketch parallelogram on XY and extrude ---
        result = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(base, 0)
            .lineTo(base + slant, height)
            .lineTo(slant, height)
            .close()
            .extrude(thickness)
        )
    
        # Determine global XY center from bounding box of the prism
        bb0 = result.val().BoundingBox()
        cx = (bb0.xmin + bb0.xmax) / 2.0
        cy = (bb0.ymin + bb0.ymax) / 2.0
    
        # --- Step 2: Sketch square on top face ---
        # --- Step 3: Cut the square through all ---
        result = (
            result
            .faces(">Z").workplane(centerOption="ProjectedOrigin")
            .center(cx, cy)
            .rect(square_side, square_side)
            .cutThruAll()
        )
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Expected bounding box from original parallelogram points
        xs = [0.0, base, base + slant, slant]
        ys = [0.0, 0.0, height, height]
        expected_xlen = max(xs) - min(xs)
        expected_ylen = max(ys) - min(ys)
        expected_zlen = thickness
    
        assert abs(bb.xlen - expected_xlen) < TOL, f"Overall X length: expected {expected_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - expected_ylen) < TOL, f"Overall Y length: expected {expected_ylen}, got {bb.ylen}"
        assert abs(bb.zlen - expected_zlen) < TOL, f"Overall Z length: expected {expected_zlen}, got {bb.zlen}"
    
        # Volume check
        area_parallelogram = base * height
        vol_expected = area_parallelogram * thickness - (square_side * square_side * thickness)
        vol_actual = solid.Volume()
        assert abs(vol_actual - vol_expected) / vol_expected < 1e-3, (
            f"Volume: expected {vol_expected:.3f}, got {vol_actual:.3f}"
        )
    
        # Exactly one solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Only planar faces expected
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Face count: 6 outer faces + 4 inner faces from square through cut = 10 planar faces
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 10, f"Planar faces: expected 10, got {plane_faces}"
    
        # Top and bottom each remain a single planar face (with a hole wire)
        assert result.faces(">Z").size() == 1, f"Top faces (>Z): expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom faces (<Z): expected 1, got {result.faces('<Z').size()}"
    
        # Robust hole verification using isInside sampling along Z at the hole center
        # Points inside the square cut should be outside the solid for multiple Z values.
        z_samples = [bb.zmin + 0.5, bb.zmin + thickness / 2.0, bb.zmax - 0.5]
        for z in z_samples:
            inside = solid.isInside((cx, cy, z), tolerance=1e-6)
            assert inside is False, (
                f"Hole void check at z={z:.3f}: expected point ({cx:.3f},{cy:.3f},{z:.3f}) to be outside solid, got inside={inside}"
            )
    
        # Material check at a point away from the hole, still within the parallelogram
        material_pt = (10.0, height / 2.0, thickness / 2.0)
        assert solid.isInside(material_pt, tolerance=1e-6) is True, (
            f"Material check: expected point {material_pt} to be inside solid, but it is outside."
        )
    
        # Extra: ensure the square corners at mid-Z are also void
        half = square_side / 2.0
        corner_pts = [
            (cx + half - 1e-3, cy + half - 1e-3, thickness / 2.0),
            (cx - half + 1e-3, cy + half - 1e-3, thickness / 2.0),
            (cx + half - 1e-3, cy - half + 1e-3, thickness / 2.0),
            (cx - half + 1e-3, cy - half + 1e-3, thickness / 2.0),
        ]
        for p in corner_pts:
            inside = solid.isInside(p, tolerance=1e-6)
            assert inside is False, f"Hole corner void check: expected point {p} outside solid, got inside={inside}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00039365/gpt_generated.stl')
