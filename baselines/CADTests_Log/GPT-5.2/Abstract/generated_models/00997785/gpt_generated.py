import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def _report(wp: cq.Workplane, label: str, expected=None):
        """Intermediate debug reporting helper (print only, no asserts)."""
        shape = wp.val()
        bb = shape.BoundingBox()
        vol = shape.Volume()
        faces = wp.faces().size()
        edges = wp.edges().size()
        verts = wp.vertices().size()
    
        print(f"[{label}] BoundingBox (xlen,ylen,zlen)=({bb.xlen:.3f},{bb.ylen:.3f},{bb.zlen:.3f})")
        print(
            f"[{label}] BoundingBox mins/maxs: "
            f"x=({bb.xmin:.3f},{bb.xmax:.3f}) y=({bb.ymin:.3f},{bb.ymax:.3f}) z=({bb.zmin:.3f},{bb.zmax:.3f})"
        )
        print(f"[{label}] Volume={vol:.3f}")
        print(f"[{label}] Counts: faces={faces}, edges={edges}, vertices={verts}")
    
        if expected:
            exp_bb = expected.get("bb", None)
            exp_vol = expected.get("vol", None)
    
            ok_bb = True
            ok_vol = True
    
            if exp_bb is not None:
                dx = abs(bb.xlen - exp_bb[0])
                dy = abs(bb.ylen - exp_bb[1])
                dz = abs(bb.zlen - exp_bb[2])
                ok_bb = (dx < 1e-3 and dy < 1e-3 and dz < 1e-3)
                print(
                    f"[{label}] Expected BB (xlen,ylen,zlen)=({exp_bb[0]:.3f},{exp_bb[1]:.3f},{exp_bb[2]:.3f}) "
                    f"-> deltas=({dx:.3g},{dy:.3g},{dz:.3g})"
                )
    
            if exp_vol is not None:
                dv = abs(vol - exp_vol)
                ok_vol = (dv / exp_vol < 1e-3) if exp_vol != 0 else (dv < 1e-6)
                print(f"[{label}] Expected Vol={exp_vol:.3f} -> delta={dv:.3g}")
    
            print(f"[{label}] {'PASS' if (ok_bb and ok_vol) else 'MISMATCH: expected values differ'}")
    
    
    def create_cad() -> cq.Workplane:
        # ---------------- Parameters ----------------
        R_hex = 20.0      # circumradius (center-to-vertex)
        h_hex = 10.0
    
        a_sq = 18.0       # square side length
        h_sq = 8.0
    
        rot_sq_deg = 45.0  # not a multiple of 60°, so not parallel to hex edges
    
        TOL = 1e-2
    
        # --- Step 1: Base regular hexagon prism ---
        # polygon(nSides, diameter) uses circumcircle diameter = 2*R
        hex_diam = 2 * R_hex
        base = cq.Workplane("XY").polygon(6, hex_diam).extrude(h_hex)
    
        # --- Debug: Step 1 ---
        # CadQuery's default orientation for polygon(6, ...) yields:
        # xlen = 2*R, ylen = sqrt(3)*R (observed in the run)
        exp_x = 2 * R_hex
        exp_y = math.sqrt(3) * R_hex
        exp_z = h_hex
        base_area = (3 * math.sqrt(3) / 2.0) * (R_hex ** 2)
        exp_vol = base_area * h_hex
        _report(base, "Step 1 - Hex prism", expected={"bb": (exp_x, exp_y, exp_z), "vol": exp_vol})
        print(f"[Step 1 - Hex prism] Expected: xlen≈2*R={exp_x:.3f}, ylen≈sqrt(3)*R={exp_y:.3f}, zlen={h_hex:.3f}")
        print(f"[Step 1 - Hex prism] Expected faces: 8; actual={base.faces().size()}")
    
        # --- Step 2: Add rotated square prism on top ---
        tiered = (
            base
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(a_sq, a_sq)
            .rotate((0, 0, 0), (0, 0, 1), rot_sq_deg)
            .extrude(h_sq, combine=True)
        )
    
        # --- Debug: Step 2 ---
        sq_bb = a_sq * math.sqrt(2)  # rotated square axis-aligned bbox size
        exp_x2 = max(exp_x, sq_bb)
        exp_y2 = max(exp_y, sq_bb)
        exp_z2 = h_hex + h_sq
        exp_vol2 = exp_vol + (a_sq * a_sq * h_sq)
        _report(
            tiered,
            "Step 2 - Add rotated square tier",
            expected={"bb": (exp_x2, exp_y2, exp_z2), "vol": exp_vol2},
        )
        print(f"[Step 2 - Add rotated square tier] Expected zlen={exp_z2:.3f}")
        print(f"[Step 2 - Add rotated square tier] Rotated square bbox: a*sqrt(2)={sq_bb:.3f}")
        print(f"[Step 2 - Add rotated square tier] Cylindrical faces (should be 0): {tiered.faces('%Cylinder').size()}")
        print(f"[Step 2 - Add rotated square tier] Planar faces: {tiered.faces('%Plane').size()}")
    
        # ---------------- Final object verification ----------------
        final = tiered
        solid = final.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
    
        # Overall dimensions
        assert abs(bb.zlen - exp_z2) < TOL, f"Overall height zlen: expected {exp_z2}, got {bb.zlen}"
        assert abs(bb.xlen - exp_x2) < TOL, f"Overall xlen: expected {exp_x2}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y2) < TOL, f"Overall ylen: expected {exp_y2}, got {bb.ylen}"
    
        # Centering in XY
        c = solid.Center()
        assert abs(c.x) < TOL, f"Center x: expected ~0, got {c.x}"
        assert abs(c.y) < TOL, f"Center y: expected ~0, got {c.y}"
    
        # Volume check (tight, should match well here)
        rel_err = abs(vol - exp_vol2) / exp_vol2
        assert rel_err < 2e-3, f"Volume: expected {exp_vol2}, got {vol} (rel err {rel_err})"
    
        # No cylinders expected
        cyl_faces = final.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Containment checks for tiers
        assert solid.isInside((0, 0, h_hex / 2.0)), "Containment: expected point inside hex base"
        assert solid.isInside((0, 0, h_hex + h_sq / 2.0)), "Containment: expected point inside square tier"
    
        # Point outside square tier near bbox corner at upper height should be outside
        assert not solid.isInside((bb.xlen / 2.0 * 0.95, bb.ylen / 2.0 * 0.95, h_hex + h_sq / 2.0)), (
            "Containment: expected near-bbox corner point to be outside upper tier"
        )
    
        # Planar face count conservative lower bound
        planar_faces = final.faces("%Plane").size()
        assert planar_faces >= 12, f"Planar face count: expected >= 12, got {planar_faces}"
    
        return final
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00997785/gpt_generated.stl')
