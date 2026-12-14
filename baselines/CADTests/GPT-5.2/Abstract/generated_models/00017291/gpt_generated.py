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
        S = 40.0  # cube side length
        q = S / 4.0  # prism is 1/4 linear scale of cube in X/Y/Z (bounding-box wise)
    
        # --- Step 1: Large cube (centered at origin) ---
        cube = cq.Workplane("XY").box(S, S, S, centered=True)
    
        # --- Step 2: Right triangular prism (BB: q x q x q) ---
        # Right triangle in XY with legs q (along +X and +Y), right angle at origin, extruded +Z by q.
        prism_local = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(q, 0)
            .lineTo(0, q)
            .close()
            .extrude(q)  # from z=0 to z=q
        )
    
        # --- Step 3: Position prism to touch cube at +X,+Y corner, align two edges ---
        # Prism spans:
        #   x in [S/2, S/2+q], y in [S/2, S/2+q], z in [S/2-q, S/2]
        prism = prism_local.translate((S / 2.0, S / 2.0, S / 2.0 - q))
    
        # --- Step 4: Combine into a single returned object (touching, but no overlap) ---
        # Note: touching-only solids typically remain separate solids (compound) after union.
        result = cube.union(prism)
    
        # --- Final object verification ---
        TOL = 1e-2
        shape = result.val()
        bb = shape.BoundingBox()
    
        # Overall bounding box:
        assert abs(bb.xlen - (S + q)) < TOL, f"Overall X length: expected {S+q}, got {bb.xlen}"
        assert abs(bb.ylen - (S + q)) < TOL, f"Overall Y length: expected {S+q}, got {bb.ylen}"
        assert abs(bb.zlen - S) < TOL, f"Overall Z length: expected {S}, got {bb.zlen}"
    
        # Extents
        assert abs(bb.xmin - (-S / 2.0)) < TOL, f"X min: expected {-S/2.0}, got {bb.xmin}"
        assert abs(bb.ymin - (-S / 2.0)) < TOL, f"Y min: expected {-S/2.0}, got {bb.ymin}"
        assert abs(bb.zmin - (-S / 2.0)) < TOL, f"Z min: expected {-S/2.0}, got {bb.zmin}"
        assert abs(bb.xmax - (S / 2.0 + q)) < TOL, f"X max: expected {S/2.0+q}, got {bb.xmax}"
        assert abs(bb.ymax - (S / 2.0 + q)) < TOL, f"Y max: expected {S/2.0+q}, got {bb.ymax}"
        assert abs(bb.zmax - (S / 2.0)) < TOL, f"Z max: expected {S/2.0}, got {bb.zmax}"
    
        # Should be two solids (touching but not overlapping)
        nsol = result.solids().size()
        assert nsol == 2, f"Solids count: expected 2 (touching, non-overlapping), got {nsol}"
    
        # Volume check: compound volume should be sum of volumes (no overlap)
        cube_vol = S**3
        prism_vol = 0.5 * q * q * q  # (1/2*q*q) area * q height
        expected_total_vol = cube_vol + prism_vol
        actual_total_vol = shape.Volume()
        assert abs(actual_total_vol - expected_total_vol) / expected_total_vol < 1e-3, (
            f"Total volume: expected {expected_total_vol:.6f}, got {actual_total_vol:.6f}"
        )
    
        # Verify each solid volume matches expectation (independent confirmation)
        solids = result.solids().vals()
        vols = sorted([s.Volume() for s in solids])
        expected_vols = sorted([cube_vol, prism_vol])
        assert abs(vols[0] - expected_vols[0]) / expected_vols[0] < 1e-3, (
            f"Small solid volume: expected {expected_vols[0]:.6f}, got {vols[0]:.6f}"
        )
        assert abs(vols[1] - expected_vols[1]) / expected_vols[1] < 1e-3, (
            f"Large solid volume: expected {expected_vols[1]:.6f}, got {vols[1]:.6f}"
        )
    
        # Touching check: the cube top corner point should lie on/inside BOTH solids
        # (for a boundary point, isInside may return True depending on tolerance; use a small tolerance).
        corner = (S / 2.0, S / 2.0, S / 2.0)
        inside_flags = [s.isInside(corner, tolerance=1e-6) for s in solids]
        assert all(inside_flags), (
            f"Touching at corner {corner}: expected point to be on/inside both solids, got {inside_flags}"
        )
    
        # Edge alignment intent (co-planarity with cube top): prism has material at z=+S/2 exactly.
        # Check line intersection along -Z from a point slightly above the cube/prism corner hits a face at zmax.
        probe_pt = (S / 2.0 + q * 0.25, S / 2.0 + q * 0.25, S / 2.0 + 1.0)
        hits = shape.facesIntersectedByLine(probe_pt, (0, 0, -1), tol=1e-4)
        assert len(hits) >= 1, f"Top intersection: expected >=1 face hit from {probe_pt} along -Z, got {len(hits)}"
        hit_zs = [f.CenterOfBoundBox().z for f in hits]
        assert any(abs(z - (S / 2.0)) < 5e-2 for z in hit_zs), (
            f"Top plane z: expected a hit near z={S/2.0}, got hit face center z values {hit_zs}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00017291/gpt_generated.stl')
