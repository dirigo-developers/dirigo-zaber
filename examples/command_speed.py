import time

from zaber_motion import Units
from zaber_motion.ascii import Connection

import numpy as np
import matplotlib.pyplot as plt


N = 10


t = np.zeros((N,))

with Connection.open_serial_port("COM5") as connection:

    device_list = connection.detect_devices()
    axis = device_list[0].get_axis(1)

    axis.move_absolute(1.5, unit=Units.LENGTH_MILLIMETRES)

    for i in range(N):
        print(f"moving at velo {100 * ((-1)**i)}")
        axis.move_velocity(25 * ((-1)**i), unit=Units.VELOCITY_MICROMETRES_PER_SECOND)
        t[i] = time.perf_counter()

        time.sleep(.1)

    axis.move_absolute(1.5, unit=Units.LENGTH_MILLIMETRES)
    axis.stop()


dt = np.diff(t) * 1000

plt.hist(dt, bins=np.arange(10,15,0.05))
plt.show()


