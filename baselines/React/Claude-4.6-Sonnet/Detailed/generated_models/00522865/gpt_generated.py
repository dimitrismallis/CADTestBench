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
        # Dimensions
        base_l = 1.5
        base_w = 1.2
        base_h = 0.147638
    
        hollow_l = 0.975
        hollow_w = 0.675
        hollow_d = 0.11811
    
        rect2_l = 1.25274
        rect2_w = 0.982742
        rect2_h = 0.041339
    
        rect3_l = 0.059055
        rect3_w = 0.11811
        rect3_h = 0.088583
    
        dist_from_end = 0.390573    # from end of second rect
        dist_from_side = 0.314204   # from side of second rect
    
        # Step 1: Create base centered at origin
        base = cq.Workplane("XY").box(base_l, base_w, base_h)
    
        # Step 2: Cut hollow in center of base from top
        # The hollow goes down from the top face
        # Top of base is at Z = base_h/2
        # We cut 0.11811 deep from the top
        base = (
            base
            .faces(">Z").workplane()
            .rect(hollow_l, hollow_w)
            .cutBlind(hollow_d)
        )
    
        # Step 3: Add second rectangle on top of base, centered
        # Top of base is at Z = base_h/2
        # Second rect sits on top, so its bottom is at base_h/2
        # Center of second rect Z = base_h/2 + rect2_h/2
        rect2_z = base_h / 2 + rect2_h / 2
        rect2 = cq.Workplane("XY").box(rect2_l, rect2_w, rect2_h).translate((0, 0, rect2_z))
    
        # Step 4: Add third rectangle on top of second rectangle
        # Top of second rect is at base_h/2 + rect2_h
        # Third rect sits on top: center Z = base_h/2 + rect2_h + rect3_h/2
        rect3_z = base_h / 2 + rect2_h + rect3_h / 2
    
        # Position from end and side of second rectangle
        # "from the end" = from the end along length direction (X)
        # Center X of third rect = half_length_of_rect2 - dist_from_end
        # But we need to account for the third rect's own half-length
        # "0.390573 from the end" likely means the near edge is 0.390573 from the end
        # So center X = rect2_l/2 - dist_from_end + rect3_l/2... 
        # OR it means center is at rect2_l/2 - dist_from_end
        # Let's interpret as center position from center of rect2:
        rect3_x = rect2_l / 2 - dist_from_end
        rect3_y = rect2_w / 2 - dist_from_side
    
        rect3 = (
            cq.Workplane("XY")
            .box(rect3_l, rect3_w, rect3_h)
            .translate((rect3_x, rect3_y, rect3_z))
        )
    
        # Step 5: Mirror third rectangle on opposite side (mirror about X axis, i.e., negate Y)
        rect3_mirror = (
            cq.Workplane("XY")
            .box(rect3_l, rect3_w, rect3_h)
            .translate((rect3_x, -rect3_y, rect3_z))
        )
    
        # Combine all parts
        assembly = base.union(rect2).union(rect3).union(rect3_mirror)
    
        # Step 6: Translate so base is centered vertically at half height
        # Currently base center is at Z=0, base spans from -base_h/2 to +base_h/2
        # "centered vertically at its half height" means base bottom at Z=0
        # So translate by +base_h/2
        assembly = assembly.translate((0, 0, base_h / 2))
    
        return assembly
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00522865/gpt_generated.stl')
