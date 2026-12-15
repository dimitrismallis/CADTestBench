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
        R1 = 20.0          # base cylinder radius
        H1 = 30.0          # base cylinder height
        R2 = R1 / 2.0      # top cylinder radius (half of base radius)
        H2 = 12.0          # top cylinder height (smaller than H1)
    
        # --- Step 1: Base cylinder (circle sketch -> extrude) ---
        result = cq.Workplane("XY").circle(R1).extrude(H1)
    
        # --- Step 2: Sketch smaller concentric circle on top face ---
        # --- Step 3: Extrude smaller circle upward to form second tier ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").circle(R2).extrude(H2)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        exp_diam = 2 * R1
        exp_height = H1 + H2
        assert abs(bb.xlen - exp_diam) < TOL, f"X size: expected {exp_diam}, got {bb.xlen}"
        assert abs(bb.ylen - exp_diam) < TOL, f"Y size: expected {exp_diam}, got {bb.ylen}"
        assert abs(bb.zlen - exp_height) < TOL, f"Z size: expected {exp_height}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - exp_height) < TOL, f"Z max: expected {exp_height}, got {bb.zmax}"
    
        # Solid count: should be a single fused solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume check: sum of two cylinders (they share a face but no volume overlap)
        exp_vol = math.pi * (R1**2) * H1 + math.pi * (R2**2) * H2
        got_vol = solid.Volume()
        assert abs(got_vol - exp_vol) / exp_vol < 1e-3, f"Volume: expected {exp_vol}, got {got_vol}"
    
        # Face type / counts (deterministic for this shape)
        # Planar: bottom, top of small cylinder, and the annular "ring" on top of base around the small cylinder => 3 planar faces
        # Cylindrical: outer wall of base + outer wall of top => 2 cylindrical faces
        n_cyl = result.faces("%Cylinder").size()
        n_pln = result.faces("%Plane").size()
        assert n_cyl == 2, f"Cylindrical faces: expected 2, got {n_cyl}"
        assert n_pln == 3, f"Planar faces: expected 3, got {n_pln}"
    
        # Two circular top/bottom edges plus two circular edges at the step => 4 circular edges total
        n_circ_edges = result.edges("%Circle").size()
        assert n_circ_edges == 4, f"Circular edges: expected 4, got {n_circ_edges}"
    
        # Symmetry / concentricity: center of mass should lie on the Z axis (x=y=0)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"Center of mass X: expected 0, got {com.x}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected 0, got {com.y}"
        assert 0.0 < com.z < exp_height, f"Center of mass Z: expected between 0 and {exp_height}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00995843/gpt_generated.stl')
