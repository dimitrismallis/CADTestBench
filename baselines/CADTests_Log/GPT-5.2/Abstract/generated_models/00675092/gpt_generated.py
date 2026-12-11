import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        base = 60.0          # triangle leg along +X
        height = 40.0        # triangle leg along +Y
        thickness = 3.0      # "marginal" extrude in +Z
    
        TOL = 1e-3
    
        # --- Step 1: Create right-triangle profile on XY ---
        # Right angle at origin: (0,0), other points (base,0) and (0,height)
        tri_profile = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(base, 0)
            .lineTo(0, height)
            .close()
        )
    
        # --- Debug: Step 1 ---
        # Note: at this stage there is no solid yet; val() is expected to be a Wire.
        tri_shape = tri_profile.val()
        bb1 = tri_shape.BoundingBox()
        expected_area = 0.5 * base * height
        print(f"[Step 1 - Triangle profile] Type: {type(tri_shape)} (expected: Wire-like)")
        print(f"[Step 1 - Triangle profile] BoundingBox: x={bb1.xlen:.3f}, y={bb1.ylen:.3f}, z={bb1.zlen:.3f} (expected z~0)")
        print(f"[Step 1 - Triangle profile] Expected footprint: x={base:.3f}, y={height:.3f}")
        print(f"[Step 1 - Triangle profile] Faces count: {tri_profile.faces().size()} (expected: 0, wire only)")
        print(f"[Step 1 - Triangle profile] Edges count: {tri_profile.edges().size()} (expected: 3)")
        print(f"[Step 1 - Triangle profile] Area (wire as face via .close() isn't a face yet): using pending wire; expected triangle area={expected_area:.3f}")
        print(f"[Step 1 - Triangle profile] {'PASS' if abs(bb1.xlen-base)<TOL and abs(bb1.ylen-height)<TOL else 'MISMATCH: profile bbox not as expected'}")
    
        # --- Step 2: Extrude the triangle marginally to make a prism ---
        result = tri_profile.extrude(thickness)
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        vol2 = solid2.Volume()
        expected_vol2 = expected_area * thickness
        print(f"[Step 2 - Extrude] BoundingBox: x={bb2.xlen:.3f}, y={bb2.ylen:.3f}, z={bb2.zlen:.3f} (expected z={thickness:.3f})")
        print(f"[Step 2 - Extrude] Volume: {vol2:.3f}, expected: {expected_vol2:.3f}")
        print(f"[Step 2 - Extrude] Faces: {result.faces().size()} (expected: 5 for triangular prism)")
        print(f"[Step 2 - Extrude] Planar faces: {result.faces('%Plane').size()} (expected: 5)")
        print(f"[Step 2 - Extrude] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 0)")
        print(f"[Step 2 - Extrude] {'PASS' if abs(bb2.xlen-base)<TOL and abs(bb2.ylen-height)<TOL and abs(bb2.zlen-thickness)<TOL else 'MISMATCH: extrude dimensions wrong'}")
    
        # --- Final object verification ---
        final_solid = result.val()
        bb = final_solid.BoundingBox()
        vol = final_solid.Volume()
    
        # Overall extents
        assert abs(bb.xlen - base) < 1e-6, f"Overall X length: expected {base}, got {bb.xlen}"
        assert abs(bb.ylen - height) < 1e-6, f"Overall Y length: expected {height}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < 1e-6, f"Overall Z length: expected {thickness}, got {bb.zlen}"
    
        # Should be a single solid triangular prism
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Face topology: triangular prism => 5 faces, all planar
        assert result.faces().size() == 5, f"Faces: expected 5 (triangular prism), got {result.faces().size()}"
        assert result.faces("%Plane").size() == 5, f"Planar faces: expected 5, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Volume check
        expected_vol = 0.5 * base * height * thickness
        assert abs(vol - expected_vol) / expected_vol < 1e-6, f"Volume: expected {expected_vol}, got {vol}"
    
        # Sanity: center of mass should lie inside the solid
        com = cq.Shape.centerOfMass(final_solid)
        assert final_solid.isInside((com.x, com.y, com.z), tolerance=1e-6), f"Center of mass should be inside solid; COM={com.toTuple()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00675092/gpt_generated.stl')
