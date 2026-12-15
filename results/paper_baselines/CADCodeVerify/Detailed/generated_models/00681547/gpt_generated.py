import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    height = 0.043025      # X direction (height)
    width = 0.985934       # Y direction
    extrude_height = 1.39258  # Prism height
    top_edge = height - 1.19693  # Length of each new top edge segment

    # Each cut width from side
    cut_width = (width - 0.563939) / 2

    # Rectangle corners (centered at origin)
    x0 = -height/2
    x1 = height/2
    y0 = -width/2
    y1 = width/2

    # The two top corners are cut off, so the top edge is shorter and offset from the sides
    # The cuts start at (x0, y1-cut_width) and (x1, y1-cut_width)
    # The new top edge runs from (x0+top_edge, y1) to (x1-top_edge, y1)

    pts = [
        (x0, y0),                        # bottom left
        (x1, y0),                        # bottom right
        (x1, y1 - cut_width),            # right vertical up to start of cut
        (x1 - top_edge, y1),             # right cut point (top right)
        (x0 + top_edge, y1),             # left cut point (top left)
        (x0, y1 - cut_width),            # left vertical up to start of cut
    ]

    result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(extrude_height)
    )
    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00681547/gpt_generated.stl')