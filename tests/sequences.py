import time

from zaber_motion import Units, Measurement
from zaber_motion.ascii import Connection

import matplotlib.pyplot as plt
import numpy as np

t, p = [], []

with Connection.open_serial_port("COM5") as connection:
    #connection.enable_alerts()

    device_list = connection.detect_devices()
    print("Found {} devices".format(len(device_list)))

    device = device_list[0]
    axis = device.get_axis(1)
    

    num_streams = device.settings.get('stream.numstreams')
    print('Number of streams possible:', num_streams)

    axis.move_absolute(0.5, Units.LENGTH_MILLIMETRES)

    stream = device.streams.get_stream(1)
    stream.setup_live(1)

    t0 = time.perf_counter()
    stream.wait(0.25, Units.TIME_SECONDS)

    stream.set_max_speed(0.05, Units.VELOCITY_MILLIMETRES_PER_SECOND)
    stream.line_absolute(Measurement(0.513, Units.LENGTH_MILLIMETRES))

    stream.set_max_speed(0.1, Units.VELOCITY_MILLIMETRES_PER_SECOND)
    stream.line_absolute(Measurement(0.538, Units.LENGTH_MILLIMETRES))

    stream.set_max_speed(0.05, Units.VELOCITY_MILLIMETRES_PER_SECOND)
    stream.line_absolute(Measurement(0.550, Units.LENGTH_MILLIMETRES))

    stream.wait(0.25, Units.TIME_SECONDS)
    stream.line_absolute(Measurement(0.538, Units.LENGTH_MILLIMETRES))

    stream.set_max_speed(0.1, Units.VELOCITY_MILLIMETRES_PER_SECOND)
    stream.line_absolute(Measurement(0.513, Units.LENGTH_MILLIMETRES))

    stream.set_max_speed(0.05, Units.VELOCITY_MILLIMETRES_PER_SECOND)
    stream.line_absolute(Measurement(0.500, Units.LENGTH_MILLIMETRES))

    t1 = time.perf_counter()

    while True:
        new_pos = axis.get_position(Units.LENGTH_MILLIMETRES)
        p.append(new_pos)
        t.append(time.perf_counter())

        if not stream.is_busy():
            break

    stream.disable()

print(f"Time to communicate commands {t1-t0}")

t = np.array(t)
p = np.array(p)
plt.plot(t - t[0], p, marker='o', color='b', linestyle='-')

plt.xlabel('Time (s)')
plt.ylabel('Position (mm)')
plt.grid(True)
plt.show()

    