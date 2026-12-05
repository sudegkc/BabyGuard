import cv2
import numpy as np


def draw_signal_graph(
    signal,
    title="Experimental Optical Signal",
    width=640,
    height=180
):

    graph = np.full(
        (height, width, 3),
        (25, 30, 35),
        dtype=np.uint8
    )

    cv2.putText(
        graph,
        title,
        (15, 25),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (255, 255, 255),
        1
    )

    for y in range(45, height - 10, 25):

        cv2.line(
            graph,
            (10, y),
            (width - 10, y),
            (55, 60, 65),
            1
        )

    if len(signal) < 2:

        cv2.putText(
            graph,
            "Waiting for usable signal...",
            (15, height // 2),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (160, 160, 160),
            1
        )

        return graph

    signal = np.array(signal, dtype=float)

    amplitude = np.max(np.abs(signal))

    normalized = signal / (amplitude + 1e-8)

    x_values = np.linspace(
        10,
        width - 10,
        len(signal)
    )

    center_y = (height + 40) / 2

    y_values = (
        center_y
        - normalized * (height - 60) / 2
    )

    points = np.column_stack(
        (x_values, y_values)
    ).astype(np.int32)

    cv2.polylines(
        graph,
        [points],
        False,
        (100, 230, 160),
        2
    )

    return graph