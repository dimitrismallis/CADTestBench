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
        # Define a right triangle in XY plane with vertices:
        # A(0,0), B(base,0), C(0,height)
        base = 40.0
        tri_h = 30.0
        extrude_h = 20.0
    
        # --- Step 1: Create 2D triangular profile on XY plane ---
        tri = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(base, 0)
            .lineTo(0, tri_h)
            .close()
        )
    
        # --- Step 2: Extrude profile to form a triangular prism ---
        result = tri.extrude(extrude_h)
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions: since triangle spans x:[0,base], y:[0,tri_h], z:[0,extrude_h]
        assert abs(bb.xmin - 0.0) < TOL and abs(bb.xmax - base) < TOL, (
            f"X extents: expected [0,{base}], got [{bb.xmin},{bb.xmax}]"
        )
        assert abs(bb.ymin - 0.0) < TOL and abs(bb.ymax - tri_h) < TOL, (
            f"Y extents: expected [0,{tri_h}], got [{bb.ymin},{bb.ymax}]"
        )
        assert abs(bb.zmin - 0.0) < TOL and abs(bb.zmax - extrude_h) < TOL, (
            f"Z extents: expected [0,{extrude_h}], got [{bb.zmin},{bb.zmax}]"
        )
        assert abs(bb.xlen - base) < TOL, f"BB xlen: expected {base}, got {bb.xlen}"
        assert abs(bb.ylen - tri_h) < TOL, f"BB ylen: expected {tri_h}, got {bb.ylen}"
        assert abs(bb.zlen - extrude_h) < TOL, f"BB zlen: expected {extrude_h}, got {bb.zlen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Expected volume: (1/2 * base * tri_h) * extrude_h
        expected_vol = 0.5 * base * tri_h * extrude_h
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Faces: triangular prism should have 5 faces (2 triangular, 3 rectangular)
        # In CAD kernels, the side faces are planar; all 5 faces are planar.
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 5, f"Planar faces: expected 5, got {plane_faces}"
    
        # Top and bottom faces (parallel to XY) should be 2
        z_parallel_faces = result.faces("|Z").size()
        assert z_parallel_faces == 2, f"Faces parallel to XY (|Z): expected 2, got {z_parallel_faces}"
    
        # Center of mass should be within expected bounds
        com = cq.Shape.centerOfMass(solid)
        assert 0.0 - TOL <= com.x <= base + TOL, f"COM.x out of bounds: expected within [0,{base}], got {com.x}"
        assert 0.0 - TOL <= com.y <= tri_h + TOL, f"COM.y out of bounds: expected within [0,{tri_h}], got {com.y}"
        assert 0.0 - TOL <= com.z <= extrude_h + TOL, f"COM.z out of bounds: expected within [0,{extrude_h}], got {com.z}"
    
        # A point clearly inside should register inside; a point outside should not.
        assert solid.isInside((1.0, 1.0, extrude_h / 2.0), tolerance=1e-6), (
            "Containment: expected point (1,1,midZ) to be inside the prism, but it was not"
        )
        assert not solid.isInside((base + 1.0, tri_h + 1.0, extrude_h / 2.0), tolerance=1e-6), (
            "Containment: expected point beyond bounding box to be outside, but it was inside"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00001977/gpt_generated.stl')
