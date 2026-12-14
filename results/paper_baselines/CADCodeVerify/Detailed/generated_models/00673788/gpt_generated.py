import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    tri_base = 1.125      # along bottom edge
    tri_height = 1.3125   # along right edge

    # The remaining shape after cut should be a square with equal sides
    # Let s be the side of the final square
    # The original square must be (s + tri_base) x (s + tri_height)
    final_square_side = min(1.5 - tri_base, 1.5 - tri_height)
    base_width = final_square_side + tri_base
    base_height = final_square_side + tri_height
    height = 0.09375

    # Base rectangle
    base = cq.Workplane("XY").rect(base_width, base_height).extrude(height)

    # Triangle vertices (right angle at bottom-right corner)
    # Bottom-right corner is at (base_width/2, -base_height/2)
    x0, y0 = base_width / 2, -base_height / 2  # bottom-right corner
    x1, y1 = x0 - tri_base, y0                 # along bottom edge
    x2, y2 = x0, y0 + tri_height               # along right edge

    # Create triangle as a wire
    triangle = (
        cq.Workplane("XY")
        .moveTo(x0, y0)
        .lineTo(x1, y1)
        .lineTo(x2, y2)
        .close()
        .extrude(height + 1)  # extrude more than base height to ensure full cut
    )

    # Subtract triangle from base
    result = base.cut(triangle)
    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00673788/gpt_generated.stl')