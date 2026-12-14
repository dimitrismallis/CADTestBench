import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    square_size = 100
    thickness = 5

    # Create the base square plate
    base = cq.Workplane("XY").rect(square_size, square_size).extrude(thickness)

    # Define the right triangle to cut from the bottom-right corner
    # The right angle is at (square_size/2, -square_size/2) (bottom-right corner)
    triangle_points = [
        (square_size/2, -square_size/2),                # bottom-right corner (right angle)
        (square_size/2, square_size/2),                 # top-right corner
        (-square_size/2, -square_size/2),               # bottom-left corner
    ]

    # Create the triangle as a wire on the bottom face and cut upward
    triangle_cut = (
        cq.Workplane("XY")
        .moveTo(triangle_points[0][0], triangle_points[0][1])
        .lineTo(triangle_points[1][0], triangle_points[1][1])
        .lineTo(triangle_points[2][0], triangle_points[2][1])
        .close()
        .extrude(thickness + 1)  # ensure it cuts through
    )

    # Subtract the triangle from the base
    result = base.cut(triangle_cut)
    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00673788/gpt_generated.stl')