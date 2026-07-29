import time

from zaber_motion import Units, Measurement
from zaber_motion.ascii import Connection

import matplotlib.pyplot as plt
import numpy as np


with Connection.open_serial_port("COM5") as connection:
    #connection.enable_alerts()

    device_list = connection.detect_devices()
    print("Found {} devices".format(len(device_list)))

    device = device_list[0]
    axis = device.get_axis(1)
    old_pos = axis.get_position(Units.LENGTH_MILLIMETRES)

    # num_streams = device.settings.get('stream.numstreams')
    # print('Number of streams possible:', num_streams)

    # num_buffers = int(device.settings.get('stream.numbufs'))
    # print('Number of stream buffers:', num_buffers)

    stream = device.streams.get_stream(1)
    stream.setup_live(1)

    stream.set_max_speed(0.1, Units.VELOCITY_MILLIMETRES_PER_SECOND)
    stream.line_absolute(Measurement(0.12, Units.LENGTH_MILLIMETRES))
    stream.line_absolute(Measurement(0.45, Units.LENGTH_MILLIMETRES))
    stream.set_max_speed(0.2, Units.VELOCITY_MILLIMETRES_PER_SECOND)

    stream.line_absolute(Measurement(0.78, Units.LENGTH_MILLIMETRES))
    stream.line_absolute(Measurement(0.1, Units.LENGTH_MILLIMETRES))

    t = []
    p = []
    while True:
        new_pos = axis.get_position(Units.LENGTH_MILLIMETRES)
        p.append(new_pos)
        t.append(time.perf_counter())

        if (new_pos == old_pos) and not stream.is_busy():
            break
        else:
            old_pos = new_pos

    t = np.array(t)
    p = np.array(p)
    plt.plot(t - t[0], p, marker='o', color='b', linestyle='-')

    plt.xlabel('Time (s)')
    plt.ylabel('Position (mm)')
    plt.grid(True)
    plt.show()