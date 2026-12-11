import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        # Across-flats dimensions (hex): AF = 2*apothem
        af1 = 60.0
        af2 = 42.0
        af3 = 28.0
    
        # Extrusion heights (decreasing)
        h1 = 8.0
        h2 = 6.0
        h3 = 4.0
        h4 = 3.0
    
        # Triangle size parameter: use circumradius for polygon()
        tri_circ_diam = 20.0  # polygon(3, diameter) uses circumcircle diameter
    
        # Rotations to avoid vertex alignment between tiers
        rot1 = 0.0
        rot2 = 15.0
        rot3 = 33.0  # not a multiple of 60 or of rot2 step
        rot4 = 10.0  # triangle rotation relative to global axes
    
        # Convert hex AF -> circumradius diameter for cq polygon(n, diameter)
        # For regular hex: apothem a = R*cos(pi/6) = R*(sqrt(3)/2)
        # AF = 2a = R*sqrt(3)  => R = AF/sqrt(3) => diameter = 2*AF/sqrt(3)
        def hex_circ_diam_from_af(af: float) -> float:
            return 2.0 * af / math.sqrt(3.0)
    
        d1 = hex_circ_diam_from_af(af1)
        d2 = hex_circ_diam_from_af(af2)
        d3 = hex_circ_diam_from_af(af3)
    
        # --- Step 1: Base hex prism ---
        result = (
            cq.Workplane("XY")
            .polygon(6, d1)               # centered at origin
            .rotate((0, 0, 0), (0, 0, 1), rot1)
            .extrude(h1)
        )
    
        # --- Step 2: Second smaller rotated hex on top ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .polygon(6, d2)
            .rotate((0, 0, 0), (0, 0, 1), rot2)
            .extrude(h2)
        )
    
        # --- Step 3: Third smaller rotated hex on top ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .polygon(6, d3)
            .rotate((0, 0, 0), (0, 0, 1), rot3)
            .extrude(h3)
        )
    
        # --- Step 4: Triangle on top (rotated) ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .polygon(3, tri_circ_diam)
            .rotate((0, 0, 0), (0, 0, 1), rot4)
            .extrude(h4)
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall Z should be sum of heights (built from XY with extrudes upward)
        expected_z = h1 + h2 + h3 + h4
        assert abs(bb.zlen - expected_z) < TOL, f"Overall Z length: expected {expected_z}, got {bb.zlen}"
    
        # Overall X/Y should match the base hex circumscribed diameter extents:
        # For a regular hex, bounding box is 2R in X, and sqrt(3)R in Y if aligned.
        # But since we may rotate base by rot1=0, it's deterministic: xlen should be 2R = d1
        # ylen should be sqrt(3)*R = sqrt(3)*(d1/2) = d1*sqrt(3)/2 = AF1
        # Note: in CadQuery polygon(6, d) starts at angle=0 on +X, so this holds.
        expected_x = d1
        expected_y = af1
        assert abs(bb.xlen - expected_x) < TOL, f"Overall X length: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < TOL, f"Overall Y length: expected {expected_y}, got {bb.ylen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # All faces should be planar (prisms with straight sides, no fillets/holes)
        assert result.faces("%Plane").size() == result.faces().size(), (
            f"Face types: expected all planar; planar={result.faces('%Plane').size()} total={result.faces().size()}"
        )
    
        # Volume: sum of prism volumes = (area polygon)*height for each tier
        # Regular hex area via apothem: A = (perimeter*apothem)/2 = (6*s*a)/2 = 3*s*a
        # side s = 2a*tan(pi/6) = 2a*(1/sqrt(3)) = 2a/sqrt(3)
        # with a=AF/2 => A = 3*(2a/sqrt(3))*a = (6/sqrt(3))*a^2 = 2*sqrt(3)*a^2
        def hex_area_from_af(af: float) -> float:
            a = af / 2.0
            return 2.0 * math.sqrt(3.0) * (a ** 2)
    
        # Triangle area: A = (sqrt(3)/4)*s^2, with circumradius R and side s = sqrt(3)*R
        # polygon(3, diameter) => R = diameter/2
        def tri_area_from_circ_diam(diam: float) -> float:
            R = diam / 2.0
            s = math.sqrt(3.0) * R
            return (math.sqrt(3.0) / 4.0) * (s ** 2)
    
        v_expected = (
            hex_area_from_af(af1) * h1
            + hex_area_from_af(af2) * h2
            + hex_area_from_af(af3) * h3
            + tri_area_from_circ_diam(tri_circ_diam) * h4
        )
        v_actual = solid.Volume()
        assert abs(v_actual - v_expected) / v_expected < 0.01, (
            f"Volume: expected {v_expected:.3f}, got {v_actual:.3f}"
        )
    
        # Z-level checks: top/bottom face positions
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - expected_z) < TOL, f"Z max: expected {expected_z}, got {bb.zmax}"
    
        # Interface-vertex non-alignment checks:
        # At each interface plane Z=h1, Z=h1+h2, Z=h1+h2+h3:
        # collect vertices that lie on that Z (within tol) and assert count equals sum of both profiles
        # AND that the set of XY points contains no duplicates (i.e., 12 for hex-hex interfaces, 9 for hex-tri).
        def verts_on_z(z: float, tol: float = 1e-3):
            vs = result.vertices().vals()
            out = []
            for v in vs:
                p = v.Center()
                if abs(p.z - z) <= tol:
                    out.append((p.x, p.y, p.z))
            return out
    
        def count_unique_xy(pts, tol=1e-3):
            uniq = []
            for x, y, _ in pts:
                found = False
                for ux, uy in uniq:
                    if abs(x - ux) <= tol and abs(y - uy) <= tol:
                        found = True
                        break
                if not found:
                    uniq.append((x, y))
            return len(uniq)
    
        z12 = h1
        z23 = h1 + h2
        z34 = h1 + h2 + h3
    
        pts12 = verts_on_z(z12)
        pts23 = verts_on_z(z23)
        pts34 = verts_on_z(z34)
    
        # For fused prisms, interface vertices from both tiers exist on that plane.
        # hex-hex => 6 + 6 = 12 expected unique XY if no alignment
        assert count_unique_xy(pts12) == 12, (
            f"Interface Z={z12}: expected 12 unique XY vertices (no alignment), got {count_unique_xy(pts12)}"
        )
        assert count_unique_xy(pts23) == 12, (
            f"Interface Z={z23}: expected 12 unique XY vertices (no alignment), got {count_unique_xy(pts23)}"
        )
        # hex-triangle => 6 + 3 = 9 expected unique XY if no alignment
        assert count_unique_xy(pts34) == 9, (
            f"Interface Z={z34}: expected 9 unique XY vertices (no alignment), got {count_unique_xy(pts34)}"
        )
    
        # Sanity: top face should have 3 edges (triangle), bottom face should have 6 edges (hex)
        top_face = result.faces(">Z").val()
        bot_face = result.faces("<Z").val()
        # Use edge count of the outer wire by counting circular edges is not applicable; count all edges of face.
        top_edges = cq.Workplane(obj=top_face).edges().size()
        bot_edges = cq.Workplane(obj=bot_face).edges().size()
        assert top_edges == 3, f"Top face edges: expected 3 (triangle), got {top_edges}"
        assert bot_edges == 6, f"Bottom face edges: expected 6 (hex), got {bot_edges}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00853706/gpt_generated.stl')
