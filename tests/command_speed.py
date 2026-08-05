import time

from zaber_motion import Units, Measurement
from zaber_motion.ascii import Connection

import numpy as np
import matplotlib.pyplot as plt


N = 5000


t = np.zeros((N,))

with Connection.open_serial_port("COM5") as connection:

    device_list = connection.detect_devices()
    axis = device_list[0].get_axis(1)

    for i in range(N):
        axis.move_velocity(20 * ((-1)**i), unit=Units.VELOCITY_MICROMETRES_PER_SECOND)
        t[i] = time.perf_counter()

    axis.stop()


dt = np.diff(t) * 1000

plt.hist(dt, bins=np.arange(10,15,0.05))
plt.show()
