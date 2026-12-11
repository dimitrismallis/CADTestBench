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
        L = 120.0   # overall length in X
        W = 30.0    # overall width in Y
        H = 12.0    # extrusion height in Z
        R = 8.0     # corner fillet radius on two corners of one long edge (+Y)
    
        # --- Step 1: Base long rectangle profile on XY plane ---
        # Make a prism first (sharp corners), centered about origin in X/Y,
        # and extruded upward from Z=0 so we have an unambiguous "top" face at Z=H.
        base = cq.Workplane("XY").rect(L, W).extrude(H)
    
        # --- Step 2: Fillet two corners along one long edge (choose +Y edge) ---
        # We want the two corners on the +Y side: (x=±L/2, y=+W/2).
        # Those corners correspond to the two vertical edges whose edge center has max Y.
        # Selecting vertical edges first, then taking those with maximum Y picks the two corner edges.
        result = base.edges("|Z").edges(">Y").fillet(R)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box should remain L x W in XY, and H in Z (fillets do not change extents)
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y length: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z length: expected {H}, got {bb.zlen}"
    
        # Exactly one solid
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Top and bottom should be single planar faces
        assert result.faces(">Z").size() == 1, f"Top faces at >Z: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom faces at <Z: expected 1, got {result.faces('<Z').size()}"
    
        # Two fillets -> two cylindrical side faces (each fillet produces one cylindrical face spanning full height)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces (from 2 filleted corners): expected 2, got {cyl_faces}"
    
        # Circular edges: each fillet creates a quarter-circle on top and bottom -> 4 circular edges total
        circ_edges = result.edges("%Circle").size()
        assert circ_edges == 4, f"Circular edges: expected 4 (2 top + 2 bottom fillet arcs), got {circ_edges}"
    
        # Volume expectation:
        # Start with rectangular prism volume, subtract 2 corner cutouts:
        # Each corner cutout area removed in plan view = (R^2 - pi*R^2/4)
        base_area = L * W - 2.0 * (R * R - (math.pi * R * R) / 4.0)
        expected_vol = base_area * H
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, (
            f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f} (rel err {rel_err:.4f})"
        )
    
        # Center of mass:
        # Symmetric in X => COM.x ~ 0
        # Fillets remove material only at +Y edge => COM.y should shift slightly negative
        # Uniform extrusion => COM.z ~ H/2
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"Center of mass X: expected ~0, got {com.x}"
        assert com.y < -1e-6, f"Center of mass Y: expected negative (shift toward -Y), got {com.y}"
        assert abs(com.z - H / 2.0) < TOL, f"Center of mass Z: expected {H/2.0}, got {com.z}"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00997681/gpt_generated.stl')
