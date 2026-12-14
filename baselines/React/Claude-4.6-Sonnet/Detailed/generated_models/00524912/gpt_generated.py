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
        # Parameters
        large_length = 0.416808   # along X
        large_width  = 0.033235   # along Y
        large_height = 0.75       # along Z
    
        small_length = 0.211685   # originally along X, after 90° Z rotation → along Y
        small_width  = 0.065736   # originally along Y, after 90° Z rotation → along X
        small_height = 0.411987   # along Z
    
        padding = 0.0065309       # Z offset from base
    
        # --- Larger rectangle (door) ---
        # Centered in X and Y, starting at Z=0
        large_box = (
            cq.Workplane("XY")
            .box(large_length, large_width, large_height, centered=(True, True, False))
        )
    
        # --- Smaller rectangle (hinge) ---
        # After rotating 90° around Z:
        #   original length (0.211685) along X → now along Y
        #   original width  (0.065736) along Y → now along X (negative direction)
        # 
        # Connection at one edge of the larger rectangle:
        #   Larger rect edge in Y = large_width/2 = 0.016618
        #   Smaller rect (width now along Y) center Y = large_width/2 + small_length/2
        #   Wait - after 90° rotation around Z: length→Y, width→-X
        #
        # Let me think again:
        # Original small box in XY: length along X, width along Y
        # After 90° CCW rotation around Z: X→-Y, Y→X
        #   So length (along X) → now along -Y direction
        #   Width (along Y) → now along X direction
        #
        # For connection: the smaller rect's edge in X aligns with larger rect's edge in Y
        # Larger rect half-width in Y = large_width/2 = 0.016618
        # Smaller rect half-width in X (after rotation) = small_width/2 = 0.032868
        # 
        # Actually, let's just place the small box directly with correct dimensions
        # after rotation. The small box rotated 90° around Z has:
        #   - dimension along X = small_width = 0.065736
        #   - dimension along Y = small_length = 0.211685
        #   - dimension along Z = small_height = 0.411987
        #
        # Connect at edge: one edge of small box touches edge of large box
        # Large box edge in Y: +large_width/2 = +0.016618
        # Small box edge in Y: -small_length/2 (the near edge)
        # So: center_Y of small box = large_width/2 + small_length/2
        #                            = 0.016618 + 0.105843 = 0.122460
        #
        # For X: small box centered at X=0 (same as large box center)
        # For Z: starts at padding, center at padding + small_height/2
    
        center_y_small = large_width / 2.0 + small_length / 2.0
        center_z_small = padding + small_height / 2.0
    
        small_box = (
            cq.Workplane("XY")
            .box(small_width, small_length, small_height,
                 centered=(True, True, True))
            .translate((0, center_y_small, center_z_small))
        )
    
        # Combine both parts
        result = large_box.union(small_box)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00524912/gpt_generated.stl')
