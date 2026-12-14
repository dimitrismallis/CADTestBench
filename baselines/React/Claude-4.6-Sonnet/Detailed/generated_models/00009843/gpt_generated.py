import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Dimensions
        l1, w1, h1 = 1.40217, 0.062517, 0.75
        l2, w2, h2 = 1.27174, 0.103421, 0.75
        base_w = 1.33696
        h3 = 0.75
        angle_deg = 72.0
        angle_rad = math.radians(angle_deg)
    
        # Trapezoid top width from base angle
        offset_x = h3 / math.tan(angle_rad)
        top_w = base_w - 2 * offset_x
    
        print(f"Trapezoid: base_w={base_w}, top_w={top_w:.6f}, offset_x={offset_x:.6f}")
    
        # Trapezoid depth (Y dimension) slightly larger than w2
        # The problem says "its width is slightly longer than the width of the second rectangle"
        trap_depth = w2 * 1.15  # ~0.119 which is slightly more than w2=0.103421
    
        # Part 1: Box centered in X and Y, starting at Z=0
        part1 = (
            cq.Workplane("XY")
            .box(l1, w1, h1, centered=(True, True, False))
        )
    
        # Part 2: Box centered in X and Y, starting at Z=h1
        part2 = (
            cq.Workplane("XY")
            .transformed(offset=cq.Vector(0, 0, h1))
            .box(l2, w2, h2, centered=(True, True, False))
        )
    
        # Part 3: Isosceles trapezoid extruded in Y direction
        # Profile is in XZ plane, centered at X=0, Z starts at h1+h2
        z_base = h1 + h2  # bottom of trapezoid
    
        bx = base_w / 2.0
        tx = top_w / 2.0
    
        # Create the trapezoid profile on the XZ plane
        # The profile: bottom edge at z=z_base, top edge at z=z_base+h3
        # Extrude in Y direction (centered)
        trap_part = (
            cq.Workplane("XZ")
            .transformed(offset=cq.Vector(0, z_base, 0))
            .moveTo(-bx, 0)
            .lineTo(bx, 0)
            .lineTo(tx, h3)
            .lineTo(-tx, h3)
            .close()
            .extrude(trap_depth / 2.0)
        )
    
        # Mirror the trap_part to get symmetric extrusion in both Y directions
        trap_part2 = trap_part.mirror("XZ")
    
        # Combine all three parts
        result = part1.union(part2).union(trap_part).union(trap_part2)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00009843/gpt_generated.stl')
